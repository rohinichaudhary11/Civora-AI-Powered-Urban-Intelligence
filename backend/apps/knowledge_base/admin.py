from django.contrib import admin

from .models import KnowledgeChunk, KnowledgeDocument


@admin.register(KnowledgeDocument)
class KnowledgeDocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "organisation", "category", "verification_status", "is_synthetic", "created_at")
    list_filter = ("category", "verification_status", "is_synthetic")
    search_fields = ("title", "organisation", "category")


@admin.register(KnowledgeChunk)
class KnowledgeChunkAdmin(admin.ModelAdmin):
    list_display = ("document", "chunk_index", "page_number")
    search_fields = ("content",)
