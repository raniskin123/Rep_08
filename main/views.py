from django.db.models import Count, Q
from django.shortcuts import render

from .models import Author, Category, Comment, Note


DEMO_NOTES = [
    ('План подготовки к экзамену', 'Учеба', 'Анна Смирнова', True, 'Повторить темы по ORM, индексам и оптимизации запросов.'),
    ('Идеи для проекта', 'Работа', 'Иван Петров', False, 'Собрать список задач, проверить маршруты и шаблоны Django.'),
    ('Покупки на неделю', 'Личное', 'Мария Волкова', False, 'Купить продукты, тетради и ручки перед экзаменом.'),
    ('Ошибки в базе данных', 'Работа', 'Анна Смирнова', True, 'Проверить N+1-запросы и заменить циклы на select_related.'),
    ('Конспект по Django ORM', 'Учеба', 'Иван Петров', False, 'Разобрать values, annotate, Count, Avg и фильтрацию.'),
    ('Список книг', 'Личное', 'Мария Волкова', False, 'Добавить книги по Python, SQL и веб-разработке.'),
    ('Проверка шаблонов', 'Работа', 'Анна Смирнова', False, 'Убедиться, что шаблон не вызывает лишние запросы к связанным моделям.'),
    ('Финальное повторение', 'Учеба', 'Иван Петров', True, 'Перед сдачей проверить запуск проекта и пояснительную записку.'),
]


def ensure_demo_data():
    """Создает демонстрационные заметки один раз, если база пустая."""
    if Note.objects.exists():
        return

    categories = {
        name: Category.objects.create(name=name, slug=slug)
        for name, slug in [
            ('Учеба', 'study'),
            ('Работа', 'work'),
            ('Личное', 'personal'),
        ]
    }
    authors = {
        name: Author.objects.create(
            name=name,
            email=f'{idx}@example.com',
        )
        for idx, name in enumerate(['Анна Смирнова', 'Иван Петров', 'Мария Волкова'], start=1)
    }

    notes = []
    for title, category_name, author_name, is_pinned, text in DEMO_NOTES:
        notes.append(
            Note.objects.create(
                title=title,
                text=text,
                category=categories[category_name],
                author=authors[author_name],
                is_pinned=is_pinned,
            )
        )

    comments = []
    for index, note in enumerate(notes, start=1):
        comments.append(Comment(note=note, author_name='Проверяющий', text='Заметка проверена.'))
        if index % 2 == 0:
            comments.append(Comment(note=note, author_name='Студент', text='Добавлено уточнение.'))
    Comment.objects.bulk_create(comments)


def get_notes_queryset(request):
    """Возвращает оптимизированный queryset без N+1-запросов."""
    queryset = (
        Note.objects
        .select_related('author', 'category')
        .annotate(comments_count=Count('comments'))
        .order_by('-is_pinned', '-created_at')
    )

    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()

    if query:
        queryset = queryset.filter(
            Q(title__icontains=query)
            | Q(text__icontains=query)
            | Q(author__name__icontains=query)
        )
    if category:
        queryset = queryset.filter(category__slug=category)

    return queryset, query, category


def index(request):
    ensure_demo_data()
    notes, query, selected_category = get_notes_queryset(request)
    categories = Category.objects.order_by('name')

    return render(
        request,
        'index.html',
        {
            'notes': notes,
            'categories': categories,
            'query': query,
            'selected_category': selected_category,
        },
    )
