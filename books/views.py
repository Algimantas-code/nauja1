from django.views.generic import ListView, DetailView, FormView
from django.db.models import Avg
from django.contrib import messages
from .models import Book, Author, Genre, Rating
from .forms import RatingForm
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q


def register(request):  # registracija
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')

    else:
        form = UserCreationForm()

    return render(request, template_name="register.html", context={'form': form})

def search(request):        #filtras
    query = request.GET.get("q")
    books = Book.objects.all()
    books = books.annotate(avg_rating=Avg("ratings__stars"))
    # year_from = request.GET.get("year_from")
    # year_to = request.GET.get("year_to")

    if query:
        books = books.filter(
            Q(author__name__icontains=query) |
            Q(genres__name__icontains=query)
        ).distinct()  # distinct() – kad knyga nesidubliuotų, jei turi kelis žanrus

    context = {
        "books": books,
        "query": query,
    }
    return render(request, "book_list.html", context)

    # darbiniai
class BookListView(ListView):
    model = Book
    template_name = "book_list.html"
    context_object_name = "books"
    paginate_by = 12

    def get_queryset(self):
        qs = Book.objects.all().select_related("author").prefetch_related("genres")
        qs = qs.annotate(avg_rating=Avg("ratings__stars"))

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["authors"] = Author.objects.all()
        context["genres"] = Genre.objects.all()
        return context

class BookDetailView(DetailView, FormView):
    model = Book
    template_name = "book_detail.html"
    context_object_name = "book"
    form_class = RatingForm

    def get_success_url(self):      #po sėkmingo išsaugojimo lieku tame pačiame puslapyje
        return self.request.path

    def form_valid(self, form):     # DI pagalba
        book = self.get_object()
        rating, created = Rating.objects.update_or_create(
            book=book,
            user=self.request.user,
            defaults={"stars": form.cleaned_data["stars"]},
        )
        if created:
            messages.success(self.request, "Įvertinimas pridėtas!")
        else:
            messages.success(self.request, "Įvertinimas atnaujintas!")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        book = self.get_object()
        context["avg_rating"] = book.ratings.aggregate(avg=Avg("stars"))["avg"]

        if self.request.user.is_authenticated:  #tikrina ar vartotojas prisijunges. Su DI pagalba
            try:
                user_rating = Rating.objects.get(book=book, user=self.request.user)
                context["form"] = RatingForm(instance=user_rating)
            except Rating.DoesNotExist:
                pass
        return context
