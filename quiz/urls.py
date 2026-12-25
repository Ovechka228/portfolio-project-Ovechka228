from django.urls import path
from .views import AnswerCreateView, QuizDetailView, QuizListView, QuizCreateView, QuizUpdateView, QuizDeleteView, profile_view
from django.contrib.auth.views import LoginView
from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import (
    QuizListView, QuizCreateView, QuizUpdateView, QuizDeleteView,
    register_view, CustomLoginView, QuestionCreateView, quiz_play, QuizDetailView, profile_view, QuestionUpdateView, AnswerUpdateView, public_profile_view
)

class CustomLoginView(LoginView):
    template_name = 'quiz/login.html'

app_name = 'quiz'

urlpatterns = [
    path('', QuizListView.as_view(), name='quiz_list'),
    path('create/', QuizCreateView.as_view(), name='quiz_create'),
    path('<int:pk>/update/', QuizUpdateView.as_view(), name='quiz_update'),
    path('<int:pk>/delete/', QuizDeleteView.as_view(), name='quiz_delete'),
    path('register/', register_view, name='register'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('profile/', profile_view, name='profile'),
    path('<int:pk>/', QuizDetailView.as_view(), name='quiz_detail'),
    path('<int:quiz_pk>/questions/add/', QuestionCreateView.as_view(), name='question_create'),
    path('<int:pk>/play/', quiz_play, name='quiz_play'),
    path('questions/<int:question_pk>/answers/add/', AnswerCreateView.as_view(), name='answer_create'),
    path('logout/', LogoutView.as_view(next_page='quiz:quiz_list'), name='logout'),
    path('questions/<int:pk>/update/', QuestionUpdateView.as_view(), name='question_update'),
    path('answers/<int:pk>/update/', AnswerUpdateView.as_view(), name='answer_update'),
    path('profile/<str:username>/', public_profile_view, name='public_profile'),
]
