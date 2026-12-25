from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .models import Answer, Question, Quiz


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


class CustomLoginView(LoginView):
    template_name = 'quiz/login.html'


@login_required
def profile_view(request):
    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()
        return redirect('quiz:profile')
    return render(request, 'quiz/profile.html')


class AuthorOrAdminMixin(UserPassesTestMixin):
    def test_func(self):
        quiz = self.get_object()
        return self.request.user == quiz.creator or self.request.user.is_staff


class QuizListView(ListView):
    model = Quiz
    template_name = 'quiz/quiz_list.html'
    context_object_name = 'quizzes'


class QuizDetailView(DetailView):
    model = Quiz
    template_name = 'quiz/quiz_detail.html'
    context_object_name = 'quiz'


class QuizCreateView(LoginRequiredMixin, CreateView):
    model = Quiz
    fields = ['title', 'description', 'time_limit']
    template_name = 'quiz/quiz_form.html'
    success_url = reverse_lazy('quiz:quiz_list')

    def form_valid(self, form):
        form.instance.creator = self.request.user
        return super().form_valid(form)


class QuizUpdateView(LoginRequiredMixin, AuthorOrAdminMixin, UpdateView):
    model = Quiz
    fields = ['title', 'description', 'time_limit']
    template_name = 'quiz/quiz_form.html'
    success_url = reverse_lazy('quiz:quiz_list')


class QuizDeleteView(LoginRequiredMixin, AuthorOrAdminMixin, DeleteView):
    model = Quiz
    template_name = 'quiz/quiz_confirm_delete.html'
    success_url = reverse_lazy('quiz:quiz_list')


class QuestionCreateView(LoginRequiredMixin, CreateView):
    model = Question
    fields = ['text', 'question_type', 'media_file']
    template_name = 'quiz/question_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.quiz = get_object_or_404(Quiz, pk=self.kwargs['quiz_pk'])
        if request.user != self.quiz.creator and not request.user.is_staff:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.quiz = self.quiz
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('quiz:quiz_detail', kwargs={'pk': self.quiz.pk})


class QuestionUpdateView(LoginRequiredMixin, UpdateView):
    model = Question
    fields = ['text', 'question_type', 'media_file']
    template_name = 'quiz/question_form.html'

    def dispatch(self, request, *args, **kwargs):
        question = self.get_object()
        if request.user != question.quiz.creator and not request.user.is_staff:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse_lazy('quiz:quiz_detail', kwargs={'pk': self.object.quiz.pk})


class AnswerCreateView(LoginRequiredMixin, CreateView):
    model = Answer
    fields = ['text', 'is_correct']
    template_name = 'quiz/answer_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.question = get_object_or_404(Question, pk=self.kwargs['question_pk'])
        if request.user != self.question.quiz.creator and not request.user.is_staff:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.question = self.question
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('quiz:quiz_detail', kwargs={'pk': self.question.quiz.pk})

class AnswerUpdateView(LoginRequiredMixin, UpdateView):
    model = Answer
    fields = ['text', 'is_correct']
    template_name = 'quiz/answer_form.html'

    def dispatch(self, request, *args, **kwargs):
        answer = self.get_object()
        if request.user != answer.question.quiz.creator and not request.user.is_staff:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse_lazy('quiz:quiz_detail', kwargs={'pk': self.object.question.quiz.pk})

def quiz_play(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    questions = quiz.questions.prefetch_related('answers').all()

    if request.method == 'POST':
        score = 0
        total = questions.count()
        results = []

        for question in questions:
            correct_ids = set(question.answers.filter(is_correct=True).values_list('id', flat=True))
            selected_raw = request.POST.getlist(f'question_{question.id}')
            selected_ids = {int(val) for val in selected_raw if val.isdigit()}

            is_right = bool(correct_ids) and (selected_ids == correct_ids)
            if is_right:
                score += 1

            results.append({
                'question': question,
                'selected_ids': selected_ids,
                'correct_ids': correct_ids,
                'is_right': is_right,
            })

        return render(request, 'quiz/quiz_result.html', {
            'quiz': quiz,
            'score': score,
            'total': total,
            'results': results,
        })

    return render(request, 'quiz/quiz_play.html', {
        'quiz': quiz,
        'questions': questions,
    })

class QuizCreateView(LoginRequiredMixin, CreateView):
    model = Quiz
    fields = ['title', 'description', 'time_limit']
    template_name = 'quiz/quiz_form.html'
    success_url = reverse_lazy('quiz:quiz_list')

    def form_valid(self, form):
        form.instance.creator = self.request.user
        return super().form_valid(form)


class QuizUpdateView(LoginRequiredMixin, AuthorOrAdminMixin, UpdateView):
    model = Quiz
    fields = ['title', 'description', 'time_limit']
    template_name = 'quiz/quiz_form.html'
    success_url = reverse_lazy('quiz:quiz_list')

from django.db.models import Count, Q
from django.views.generic import ListView
from .models import Quiz


class QuizListView(ListView):
    model = Quiz
    template_name = 'quiz/quiz_list.html'
    context_object_name = 'quizzes'

    def get_queryset(self):
        queryset = (
            Quiz.objects.select_related('creator')
            .prefetch_related('questions')
            .annotate(question_count=Count('questions', distinct=True))
        )

        query = self.request.GET.get('q', '').strip()
        author = self.request.GET.get('author', '').strip()
        qtype = self.request.GET.get('qtype', '').strip()
        sort = self.request.GET.get('sort', '').strip()

        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(creator__username__icontains=query)
            )

        if author:
            queryset = queryset.filter(creator__username__icontains=author)

        if qtype in ('single', 'multiple'):
            queryset = queryset.filter(questions__question_type=qtype).distinct()

        if sort == 'time_asc':
            queryset = queryset.order_by('time_limit', '-created_at')
        elif sort == 'time_desc':
            queryset = queryset.order_by('-time_limit', '-created_at')
        elif sort == 'questions_desc':
            queryset = queryset.order_by('-question_count', '-created_at')
        else:
            queryset = queryset.order_by('-created_at')

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '').strip()
        context['author_query'] = self.request.GET.get('author', '').strip()
        context['selected_qtype'] = self.request.GET.get('qtype', '').strip()
        context['selected_sort'] = self.request.GET.get('sort', '').strip()
        return context

from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render


def public_profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    created_quizzes = profile_user.quizzes.all().order_by('-created_at')
    return render(request, 'quiz/public_profile.html', {
        'profile_user': profile_user,
        'created_quizzes': created_quizzes,
    })
