from rest_framework import serializers
from .models import FitUser

class FitUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = FitUser
        # Fields listesine senin modelindeki tüm önemli alanları ekledik
        fields = (
            'id', 'email', 'password', 'full_name', 'grade', 
            'profile_image', 'is_online', 'completion_rate', 'last_login'
        )
        
        # GÜVENLİK VE FONKSİYONEL AYARLAR:
        extra_kwargs = {
            # Şifre sadece yazılabilsin (Kayıt olurken), API'den geri okunmasın
            'password': {'write_only': True},
            
            # Email zorunlu olsun
            'email': {'required': True},
            
            # Full name boş geçilemesin
            'full_name': {'required': True}
        }

        # Bu alanlar otomatik güncellendiği için Flutter'dan manuel gönderilmesine gerek yok
        read_only_fields = ('id', 'last_login')

    # Kayıt sırasında şifreyi hashleyerek (güvenli şekilde) kaydetmek istersen:
    def create(self, validated_data):
        user = FitUser.objects.create_user(**validated_data)
        return user