from django.urls import path
from .views import QuizListView, QuizCreateView, QuizUpdateView, QuizDeleteView
from django.contrib.auth.views import LoginView

class CustomLoginView(LoginView):
    template_name = 'quiz/login.html'

app_name = 'quiz'

urlpatterns = [
    path('login/', CustomLoginView.as_view(), name='login'),
    path('', QuizListView.as_view(), name='quiz_list'),
    path('create/', QuizCreateView.as_view(), name='quiz_create'),
    path('<int:pk>/update/', QuizUpdateView.as_view(), name='quiz_update'),
    path('<int:pk>/delete/', QuizDeleteView.as_view(), name='quiz_delete'),
    
]
