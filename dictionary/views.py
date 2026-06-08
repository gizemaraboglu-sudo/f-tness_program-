import random
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.shortcuts import redirect
import io
from django.http import FileResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from django.shortcuts import render, redirect
from rest_framework import viewsets
from rest_framework.parsers import MultiPartParser, FormParser
from django.utils import timezone
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.admin.models import LogEntry
from django.contrib.auth import logout
from django.db.models import Q 

from .models import FitUser
from .serializers import FitUserSerializer


# --- API ---
class FitUserViewSet(viewsets.ModelViewSet):
    queryset = FitUser.objects.all().order_by('-last_login')
    serializer_class = FitUserSerializer
    parser_classes = (MultiPartParser, FormParser)

    def perform_create(self, serializer):
        serializer.save(last_login=timezone.now())


# --- WEB SAYFALARI ---

def student_pool(request):
    users = FitUser.objects.all().order_by('-last_login')
    return render(request, 'dictionary/ogrenciler_v2.html', {
        'users': users,
        'total_users': users.count(),
        'current_time': timezone.now()
    })


def remember_fituser_session(request, user):
    user.last_login = timezone.now()
    user.is_online = True
    user.save()
    request.session['fituser_id'] = user.id
    request.session['fituser_email'] = user.email


def terminal_login(request):
    error = None
    danger_mode = False
    admin_mode = request.GET.get('admin') == '1'

    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        is_danger = request.POST.get('danger_status') == 'true'
        admin_mode = request.POST.get('admin_mode') == '1'

        if u and p:
            u = u.strip()

            # --- DÜZELTİLMİŞ GİRİŞ MANTIĞI ---
            if admin_mode:
                admin_user = authenticate(request, username=u, password=p)
                if admin_user is not None and admin_user.is_staff:
                    login(request, admin_user)
                    return redirect('/admin/')
                else:
                    error = "YÖNETİCİ GİRİŞİ BAŞARISIZ!"
            else:
                try:
                    user = FitUser.objects.get(email__iexact=u)
                    if check_password(p, user.password) or p == user.password:
                        remember_fituser_session(request, user)
                        return redirect('terminal_page') # terminal_page ismine yönlendirdik
                    else:
                        error = "HATALI KİMLİK BİLGİLERİ!"
                except FitUser.DoesNotExist:
                    error = "KULLANICI BULUNAMADI!"
            # ---------------------------------

        else:
            error = "LÜTFEN TÜM ALANLARI DOLDURUN."

    return render(request, 'kullanici_login.html', {
        'error': error,
        'danger_mode': danger_mode,
        'admin_mode': admin_mode
    })


def password_reset_view(request):
    message = None
    error = None

    if request.method == 'POST':
        email = request.POST.get('email')
        new_password = request.POST.get('new_password')

        try:
            user = FitUser.objects.get(email=email)
            user.password = make_password(new_password)
            user.save()
            message = "ŞİFRE BAŞARIYLA SIFIRLANDI! GİRİŞ YAPABİLİRSİNİZ."
        except FitUser.DoesNotExist:
            error = "SİSTEMDE KAYITLI E-POSTA BULUNAMADI!"

    return render(request, 'kullanici_login.html', {
        'reset_mode': True,
        'error': error,
        'message': message
    })


def terminal_view(request):
    email = request.session.get('fituser_email')
    if not email:
        return redirect('login_page')
    
    # --- DÜZELTİLMİŞ YÖNLENDİRME ---
    try:
        current_fituser = FitUser.objects.get(email=email)
        
        # Eğer boy veya kilo verisi veritabanında bir değer içeriyorsa (None değilse)
        # Direkt yeni kullanıcı devamı ekranına yönlendiriyoruz.
        if current_fituser.boy and current_fituser.kilo:
            return redirect('kullanici_devami')
            
    except:
        pass
    # -------------------------------

    return render(request, 'dictionary/terminal.html', {
        'fituser_email': email
    })


def login_page(request):
    return render(request, 'kullanici_login.html', {
        'admin_mode': request.GET.get('admin') == '1'
    })


def plan_detay(request):
    # Kullanıcıdan gelen hedef (varsayılan 'fit')
    hedef = request.POST.get('hedef', 'fit') 
    
    # Seçenekleri zenginleştirdik
    veritabani = {
        'kilo_al': {
            'sabah': ['Yulaf, 2 Muz, Fıstık Ezmesi, Tam Yağlı Süt', '4 Yumurtalı Sucuklu Omlet, 2 Dilim Beyaz Ekmek, Bal', 'Peynirli Tost, Zeytin, Bol Bal ve Tahin-Pekmez'],
            'ogle': ['Izgara Tavuk Göğsü, 1 Tabak Pirinç Pilavı, Avokado', 'Kıymalı Makarna, Yoğurt, Zeytinyağlı Mevsim Salata', 'Fırın Köfte, Patates Püresi, Ayran'],
            'aksam': ['Somon Balığı, Bol Kinoa, Zeytinyağlı Brokoli', 'Dana Biftek, Fırın Patates, Mevsim Yeşillikleri', 'Tavuk Sote, Bulgur Pilavı, Cacık']
        },
        'kilo_ver': {
            'sabah': ['2 Haşlanmış Yumurta, Lor Peyniri, Bol Yeşil Yeşillik', 'Yulaflı Meyveli Yoğurt Kasesi (Şekersiz)', 'Mantarlı Omlet, Çeyrek Avokado, Yeşil Çay'],
            'ogle': ['Izgara Hindi Göğsü, Buharda Pişmiş Brokoli, 3 Kaşık Yoğurt', 'Ton Balıklı Büyük Mevsim Salatası', 'Fırın Kabak, Izgara Tavuk, Nar Ekşili Salata'],
            'aksam': ['Izgara Levrek, Bol Roka Salatası', 'Zeytinyağlı Taze Fasulye, 1 Kase Yoğurt', 'Fırın Tavuklu Sebze Dizme, Yağsız Çoban Salata']
        },
        'fit': {
            'sabah': ['Yulaf, Çilek, Badem, Süt Kasesi', 'Peynirli Omlet, 1 Dilim Tam Buğday Ekmek, Zeytin', 'Lor Peynirli ve Çörek Otlu Pratik Sandviç'],
            'ogle': ['Izgara Tavuklı Sezar Salata', 'Mercimek Çorbası, Izgara Köfte, Ayran', 'Bulgur Pilavı, Tavuklu Sebze Sote, Yoğurt'],
            'aksam': ['Fırın Somon, Kuşkonmaz, Yeşil Salata', 'Zeytinyağlı Enginar, Izgara Tavuk, Cacık', 'Bol Sebzeli Kıymalı Yemek, Yoğurt']
        }
    }
    
    # Hedefe göre listeyi al
    secenekler = veritabani.get(hedef, veritabani['fit'])
    
    # Her yemek için rastgele birini seç
    gunluk_plan = {
        'sabah': random.choice(secenekler['sabah']),
        'ogle': random.choice(secenekler['ogle']),
        'aksam': random.choice(secenekler['aksam']),
    }
    
    return render(request, 'dictionary/plan_detay.html', {
        'ogunler': gunluk_plan,
        'hedef': hedef
    })


# --- Raporlama ve Loglar ---

def raporlar_view(request):
    return render(request, 'admin/raporlar.html')

def logentry_view(request):
    # --- SADECE BU BLOK GÜVENLİ ŞEKİLDE EKLENDİ ---
    from datetime import timedelta
    filtre = request.GET.get('filtre')
    if filtre in ['gunluk', 'haftalik', 'aylik']:
        simdi = timezone.now()
        filtre_logs = LogEntry.objects.all().order_by('-action_time')
        if filtre == 'gunluk':
            filtre_logs = filtre_logs.filter(action_time__gte=simdi - timedelta(days=1))
        elif filtre == 'haftalik':
            filtre_logs = filtre_logs.filter(action_time__gte=simdi - timedelta(days=7))
        elif filtre == 'aylik':
            filtre_logs = filtre_logs.filter(action_time__gte=simdi - timedelta(days=30))
        return render(request, 'admin/sistem_isaretleri.html', {'logs': filtre_logs, 'aktif_filtre': filtre})
    # --- EKLEME ALANI BİTTİ, ALTTAKİ KODLARINA DOKUNULMADI ---

    logs = LogEntry.objects.all().order_by('-action_time')
    return render(request, 'admin/sistem_isaretleri.html', {'logs': logs})


def export_logs_pdf(request):
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)

    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, 800, "Sistem Isaretleri Raporu - Yeni Eklenenler")
    p.setFont("Helvetica", 10)
    p.drawString(50, 780, "----------------------------------------------------------------------")

    logs = LogEntry.objects.filter(action_flag=1).order_by('-action_time')

    y_position = 750
    eklenen_sayisi = logs.count()

    p.drawString(50, y_position, f"Bugune kadar toplam eklenen kisi sayisi: {eklenen_sayisi}")
    y_position -= 30

    for log in logs:
        tarih = log.action_time.strftime("%d-%m-%Y %H:%M")
        ekleyen = log.user.username if log.user else "Bilinmeyen"
        eklenen = log.object_repr

        satir = f"Tarih: {tarih} | Ekleyen: {ekleyen} | Eklenen: {eklenen}"
        p.drawString(50, y_position, satir)
        y_position -= 20

        if y_position < 50:
            p.showPage()
            p.setFont("Helvetica", 10)
            y_position = 800

    p.showPage()
    p.save()

    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename='sistem_loglari.html')


# --- ÇIKIŞ İŞLEMLERİ ---

def logout_confirm(request):
    return render(request, 'dictionary/logout_confirm.html')

def logout_action(request):
    if request.method == 'POST':
        logout(request)
        return redirect('login_page')
    return redirect('terminal_page')


# --- YENİ EKLENEN PANEL MENÜSÜ VE KAYIT FONKSİYONU ---
def kullanici_devami(request):
    email = request.session.get('fituser_email')
    if not email:
        return redirect('login_page')
    
    try:
        user = FitUser.objects.get(email=email)
        # BMI Hesaplama (Profesyonel Dokunuş)
        bmi = 0
        if user.boy and user.kilo:
            try:
                boy_m = float(user.boy) / 100
                kilo_kg = float(user.kilo)
                bmi = round(kilo_kg / (boy_m * boy_m), 1)
            except:
                bmi = 0
        
        # İlerleme (Modeldeki alanın adını doğru kullandığından emin ol, yoksa 0)
        progress = getattr(user, 'completion_rate', 0) if getattr(user, 'completion_rate', None) is not None else 0
        
        return render(request, 'dictionary/kullanici_devami.html', {
            'user': user,
            'bmi': bmi,
            'progress': progress
        })
    except FitUser.DoesNotExist:
        return redirect('login_page')

def profile_kaydet(request):
    if request.method == 'POST':
        email = request.session.get('fituser_email')
        if email:
            try:
                user = FitUser.objects.get(email=email)
                # Formdan gelen boy ve kiloyu al
                user.boy = request.POST.get('boy')
                user.kilo = request.POST.get('kilo')
                # Otomatik kaydet
                user.save()
                # Kaydettikten sonra devam sayfasına at
                return redirect('kullanici_devami')
            except FitUser.DoesNotExist:
                pass
    return redirect('terminal_page')

# --- HATA DÜZELTMEK İÇİN EKLENEN FONKSİYONLAR ---
def profil_guncelle(request):
    return render(request, 'dictionary/profil.html')

def ilerlemeler_view(request):
    return render(request, 'dictionary/ilerlemeler.html')

def sorun_bildir_view(request):
    success_message = None
    if request.method == 'POST':
        # Form verilerini burada işleyebilirsin (örneğin veritabanına kaydetme)
        success_message = "SORUNUNUZ BAŞARIYLA İLETİLDİ! EKİBİMİZ EN KISA SÜREDE İNCELEYECEK."
    return render(request, 'dictionary/sorun_bildir.html', {'success_message': success_message})