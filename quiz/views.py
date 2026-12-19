from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.views import LoginView
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Quiz


def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('quiz:quiz_list')
    else:
        form = UserCreationForm()
    return render(request, 'quiz/register.html', {'form': form})

class QuizListView(ListView):
    model = Quiz
    template_name = 'quiz/quiz_list.html'
    context_object_name = 'quizzes'

class QuizCreateView(CreateView):
    model = Quiz
    fields = ['title', 'description']
    template_name = 'quiz/quiz_form.html'
    success_url = reverse_lazy('quiz:quiz_list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)

class QuizUpdateView(UpdateView):
    model = Quiz
    fields = ['title', 'description']
    template_name = 'quiz/quiz_form.html'
    success_url = reverse_lazy('quiz:quiz_list')

class QuizDeleteView(DeleteView):
    model = Quiz
    template_name = 'quiz/quiz_confirm_delete.html'
    success_url = reverse_lazy('quiz:quiz_list')

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Quiz

class QuizListView(ListView):
    model = Quiz
    template_name = 'quiz/quiz_list.html'
    context_object_name = 'quizzes'

class QuizCreateView(LoginRequiredMixin, CreateView):
    model = Quiz
    fields = ['title', 'description']
    template_name = 'quiz/quiz_form.html'
    success_url = reverse_lazy('quiz:quiz_list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)

class AuthorOrAdminMixin(UserPassesTestMixin):
    def test_func(self):
        quiz = self.get_object()
        return self.request.user == quiz.created_by or self.request.user.is_staff

class QuizUpdateView(LoginRequiredMixin, AuthorOrAdminMixin, UpdateView):
    model = Quiz
    fields = ['title', 'description']
    template_name = 'quiz/quiz_form.html'
    success_url = reverse_lazy('quiz:quiz_list')

class QuizDeleteView(LoginRequiredMixin, AuthorOrAdminMixin, DeleteView):
    model = Quiz
    template_name = 'quiz/quiz_confirm_delete.html'
    success_url = reverse_lazy('quiz:quiz_list')

@login_required
def profile_view(request):
    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()
        return redirect('quiz:profile')
    return render(request, 'quiz/profile.html')

from django.views.generic import DetailView

class QuizDetailView(DetailView):
    model = Quiz
    template_name = 'quiz/quiz_detail.html'
    context_object_name = 'quiz'

from django.shortcuts import get_object_or_404
from .models import Question

class QuestionCreateView(LoginRequiredMixin, CreateView):
    model = Question
    fields = ['text', 'question_type', 'time_limit', 'media_file']
    template_name = 'quiz/question_form.html'

    def form_valid(self, form):
        quiz = get_object_or_404(Quiz, pk=self.kwargs['quiz_pk'])
        form.instance.quiz = quiz
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('quiz:quiz_detail', kwargs={'pk': self.kwargs['quiz_pk']})

from django.contrib.auth.views import LoginView

class CustomLoginView(LoginView):
    template_name = 'quiz/login.html'

from django.shortcuts import render, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Quiz, Question, Answer


class AnswerCreateView(LoginRequiredMixin, CreateView):
    model = Answer
    fields = ['text', 'is_correct']
    template_name = 'quiz/answer_form.html'

    def form_valid(self, form):
        question = get_object_or_404(Question, pk=self.kwargs['question_pk'])
        form.instance.question = question
        return super().form_valid(form)

    def get_success_url(self):
        question = get_object_or_404(Question, pk=self.kwargs['question_pk'])
        return reverse_lazy('quiz:quiz_detail', kwargs={'pk': question.quiz.pk})
