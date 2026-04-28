from django.db import models
from django import forms

# Create your models here.
class Member(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    password = models.CharField(max_length=255, default='')

class MemberForm(forms.ModelForm):
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    confirm_pswd = forms.CharField(
        label='enter password one more time',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    class Meta:
        model = Member
        fields = ['name', 'email', 'phone_number', 'password']
        widgets = {
            'name':         forms.TextInput(attrs={'class': 'form-control'}),
            'email':        forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
        }