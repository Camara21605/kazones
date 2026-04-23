from django.urls import path
from django.views.generic import RedirectView, TemplateView

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("home/", RedirectView.as_view(pattern_name="home", permanent=False)),
    path("service/", TemplateView.as_view(template_name="pages/service.html"), name="services"),
    path("about/", TemplateView.as_view(template_name="pages/about.html"), name="about"),
    path("privacy/", TemplateView.as_view(template_name="pages/privacy.html"), name="privacy"),
    path("contact/", TemplateView.as_view(template_name="pages/contact.html"), name="contact"),
]
