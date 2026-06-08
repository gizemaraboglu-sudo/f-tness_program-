from django.contrib.auth import views as auth_views
from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'users', views.FitUserViewSet)
# İSİM ÇAKIŞMASINI ÖNLEMEK İÇİN "basename='materyaller'" EKLENDİ:
router.register(r'materyaller', views.FitUserViewSet, basename='materyaller')

urlpatterns = [
    # Ana Sayfa
    path('', views.student_pool, name='student_pool'),

    # Giriş Ekranı
    path('terminal/', views.terminal_login, name='profil_ac'),

    # Başarılı Girişten Sonraki Sayfa
    path('profil-yapilandirma/', views.terminal_view, name='terminal_page'),

    # API ve Diğer Sayfalar
    path('api/', include(router.urls)),
    path('plan/', views.plan_detay, name='plan_page'),
    path('login/', views.login_page, name='login_page'),
    
    # urls.py içinde
    path('kullanici-paneli/', views.kullanici_devami, name='kullanici_devami'),
    path('plan-detay/', views.plan_detay, name='plan_detay'),

    # EKLEDİĞİM YENİ YOLLAR
    path('profil/', views.profil_guncelle, name='profil_sayfasi'),
    path('ilerlemeler/', views.ilerlemeler_view, name='ilerlemeler_sayfasi'),
    path('sorun-bildir/', views.sorun_bildir_view, name='sorun_bildir_sayfasi'),

    # Şifre Sıfırlama (Özel)
    path('kullanici-sifre-sifirla/', views.password_reset_view, name='kullanici_password_reset'),

    # Django'nun Standart Şifre Sıfırlama Yapısı
    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='admin/login.html'), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='admin/login.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='admin/login.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='admin/login.html'), name='password_reset_complete'),

    # Raporlama ve Loglar
    path('raporlar/', views.raporlar_view, name='raporlar'),
    path('sistem-loglari/', views.logentry_view, name='logentry'),
    path('sistem-loglari/pdf-indir/', views.export_logs_pdf, name='export_logs_pdf'),

    # Çıkış İşlemleri
    path('logout-confirm/', views.logout_confirm, name='logout_confirm'),
    path('logout-action/', views.logout_action, name='logout_action'),

    path('sifre-sifirla/', auth_views.PasswordResetView.as_view(template_name="dictionary/sifre_sifirla.html"), name="reset_password"),
    path('sifre-sifirla/gonderildi/', auth_views.PasswordResetDoneView.as_view(template_name="dictionary/sifre_sifirla_gonderildi.html"), name="password_reset_done"),
    path('sifre-sifirla/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name="dictionary/yeni_sifre_belirle.html"), name="password_reset_confirm"),
    path('sifre-sifirla/tamam/', auth_views.PasswordResetCompleteView.as_view(template_name="dictionary/sifre_sifirla_tamam.html"), name="password_reset_complete"),
]