from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from personale import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('', views.dashboard, name='dashboard'),
    path('gestione-ferie/', views.gestione_ferie, name='gestione_ferie'),
    path('registrazione/', views.registrazione, name='registrazione'),
    path('aggiungi-dipendente/', views.aggiungi_dipendente, name='aggiungi_dipendente'),
    path('elimina-dipendente/<int:dipendente_id>/', views.elimina_dipendente, name='elimina_dipendente'),
    path('modifica-dipendente/<int:dipendente_id>/', views.modifica_dipendente, name='modifica_dipendente'),
]
