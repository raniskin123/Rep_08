from django.db import models


class Author(models.Model):
    name = models.CharField('Имя автора', max_length=120, db_index=True)
    email = models.EmailField('Email', unique=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Автор'
        verbose_name_plural = 'Авторы'

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField('Название категории', max_length=80, unique=True)
    slug = models.SlugField('Slug', max_length=90, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class Note(models.Model):
    title = models.CharField('Заголовок', max_length=180, db_index=True)
    text = models.TextField('Текст заметки')
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name='notes',
        verbose_name='Автор',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='notes',
        verbose_name='Категория',
    )
    is_pinned = models.BooleanField('Закреплена', default=False, db_index=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField('Дата изменения', auto_now=True)

    class Meta:
        ordering = ['-is_pinned', '-created_at']
        indexes = [
            models.Index(fields=['category', '-created_at'], name='note_category_date_idx'),
            models.Index(fields=['author', '-created_at'], name='note_author_date_idx'),
            models.Index(fields=['is_pinned', '-created_at'], name='note_pinned_date_idx'),
        ]
        verbose_name = 'Заметка'
        verbose_name_plural = 'Заметки'

    def __str__(self):
        return self.title


class Comment(models.Model):
    note = models.ForeignKey(
        Note,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Заметка',
    )
    author_name = models.CharField('Имя автора', max_length=120)
    text = models.TextField('Текст комментария')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['note', 'created_at'], name='comment_note_date_idx'),
        ]
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'

    def __str__(self):
        return f'{self.author_name}: {self.note.title}'
