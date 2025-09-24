from django import forms
from .models import Resume

class ResumeForm(forms.ModelForm):
    INDUSTRY_CHOICES = [
        ('tech', 'Technology'),
        ('finance', 'Finance'),
        ('healthcare', 'Healthcare'),
        ('education', 'Education'),
        ('marketing', 'Marketing'),
        ('sales', 'Sales'),
        ('other', 'Other'),
    ]
    
    job_description = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 6, "placeholder": "Paste Job Description here..."}),
        required=False,
        label="Job Description"
    )
    
    industry = forms.ChoiceField(
        choices=INDUSTRY_CHOICES,
        initial='tech',
        label="Industry",
        help_text="Select the industry this resume is for to get better analysis"
    )

    class Meta:
        model = Resume
        fields = ['file', 'industry']
