from django.urls import path

from .views import SchemaChangeListView

urlpatterns = [
    path("changes/", SchemaChangeListView.as_view(), name="schema-change-list"),
]
