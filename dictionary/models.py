from django.db import models

class FitUser(models.Model):
    # Flutter'dan gelecek veriler
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128) # Gerçek projede hash'lenmeli!
    
    # Web'den veya sonradan eklenecek profil verileri
    full_name = models.CharField(max_length=100, blank=True)
    grade = models.CharField(max_length=50, default='11th_grade')
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    is_online = models.BooleanField(default=False)
    completion_rate = models.IntegerField(default=0)
    last_login = models.DateTimeField(auto_now=True)

    # Yeni eklenen alanlar
    boy = models.IntegerField(null=True, blank=True)
    kilo = models.IntegerField(null=True, blank=True)

    # Mevcut alanlarının (email, password, full_name vb.) altına tam olarak bunları ekle:
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)

    def __str__(self):
        return self.email