from django.db import models


class KnowledgeDocument(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    title = models.CharField(max_length=180)
    organisation = models.CharField(max_length=120)
    category = models.CharField(max_length=80)
    source_url = models.CharField(max_length=255, null=True)
    verification_status = models.CharField(max_length=30, default="Unverified")
    content_hash = models.CharField(max_length=64, unique=True, null=True)
    is_synthetic = models.BooleanField(default=False)
    created_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "knowledge_documents"


class KnowledgeChunk(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    document = models.ForeignKey(KnowledgeDocument, db_column="document_id", on_delete=models.CASCADE, related_name="chunks")
    chunk_index = models.IntegerField()
    content = models.TextField()
    page_number = models.IntegerField(null=True)

    class Meta:
        managed = False
        db_table = "knowledge_chunks"
