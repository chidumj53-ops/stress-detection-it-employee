from django.db import models


# 🔹 User Registration Model
class UserRegistrationModel(models.Model):
    name = models.CharField(max_length=100)
    loginid = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)
    mobile = models.CharField(max_length=10)
    email = models.EmailField()
    locality = models.CharField(max_length=100)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    status = models.CharField(max_length=100, default="active")

    def __str__(self):
        return self.name


# 🔹 Image Prediction Model
class UserImagePredictinModel(models.Model):

    user = models.ForeignKey(
        UserRegistrationModel,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    image = models.ImageField(
        upload_to='images/',   # ✅ FIXED
        null=True,
        blank=True
    )

    prediction = models.CharField(max_length=100)

    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.prediction