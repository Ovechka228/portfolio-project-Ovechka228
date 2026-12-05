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
            return redirect('quiz:home')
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
