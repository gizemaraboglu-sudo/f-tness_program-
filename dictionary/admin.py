from django.contrib import admin
from django.contrib.auth.models import Group, User
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.db import models
from .models import FitUser

# 1. Karmaşayı temizle (Hata vermemesi için try-except içinde)
try:
    admin.site.unregister(Group)
    admin.site.unregister(User)
except:
    pass

# 2. Admin Başlıkları
admin.site.site_header = "FITFLOW PRO | YÖNETİM"
admin.site.index_title = "Üye Kontrol Merkezi"

@admin.register(FitUser)
class FitUserAdmin(admin.ModelAdmin):
    # Orijinal alanlarına ve filtrelerine kesinlikle dokunulmadı!
    # Yeni eklediğimiz boy, kilo ve completion_rate alanlarını buraya ekledim:
    list_display = ('email', 'boy', 'kilo', 'completion_rate', 'last_login') 
    search_fields = ('email',)

    # SİLME VE YÖNETİCİ YAPMA AKSİYONLARINI EKLEME
    actions = ['hizli_sil', 'yonetici_yap', 'yoneticilikten_cikar']

    def get_actions(self, request):
        actions = super().get_actions(request)
        # Django'nun o araya giren orijinal onay sayfalı silme eylemini devredışı bırakıyoruz
        if 'delete_selected' in actions:
            del actions['delete_selected']
        return actions

    # 1. MEVCUT AKSİYONUN (Hızlı Sil)
    def hizli_sil(self, request, queryset):
        count = queryset.count()
        queryset.delete()  # Onay sayfasına yönlendirmeden arka planda direkt siler
        self.message_user(request, f"{count} adet kullanıcı başarıyla silindi.", messages.SUCCESS)
    hizli_sil.short_description = "Seçilenleri Sil"

    # 2. YENİ AKSİYON: TEK TIKLA YÖNETİCİ YAPMA
    def yonetici_yap(self, request, queryset):
        # Seçilen tüm kullanıcıların yetki alanlarını veritabanında True yapar
        count = queryset.update(is_staff=True, is_superuser=True)
        self.message_user(request, f"{count} kullanıcı başarıyla YÖNETİCİ yapıldı. Artık sisteme erişebilirler.", messages.SUCCESS)
    yonetici_yap.short_description = "⚡ Seçilenleri YÖNETİCİ Yap"

    # 3. YENİ AKSİYON: TEK TIKLA YÖNETİCİLİKTEN ÇIKARMA
    def yoneticilikten_cikar(self, request, queryset):
        count = queryset.update(is_staff=False, is_superuser=False)
        self.message_user(request, f"{count} kullanıcının yöneticilik yetkileri alındı.", messages.WARNING)
    yoneticilikten_cikar.short_description = "❌ Seçilenleri Yöneticilikten Çıkar"

    # ELİT WIDGET ÖZELLİĞİ: Tasarımın patlamaması için inputları özelleştiriyoruz
    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        if field:
            if not isinstance(db_field, models.BooleanField):
                field.widget.attrs.update({
                    'class': 'w-full p-4 rounded-2xl text-base font-bold bg-[#fdfdfd] border border-[#e2e8f0] color-[#1a202c] transition-all duration-300'
                })
        return field

    # ŞİFRE ŞİFRELEME (HASH) ÖZELLİĞİ: Kullanıcı eklerken şifreyi güvenli hale getirir
    def save_model(self, request, obj, form, change):
        # Eğer şifre düz metin girildiyse (kriptolanmamışsa) arkada otomatik hash'le
        if not obj.password.startswith('pbkdf2_sha256$'):
            obj.password = make_password(obj.password)
        
        super().save_model(request, obj, form, change)