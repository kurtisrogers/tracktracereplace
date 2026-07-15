from rest_framework import serializers, viewsets

from .models import ContactTraceCase


class ContactTraceCaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactTraceCase
        fields = "__all__"
        read_only_fields = ("case_reference", "opened_at")


class ContactTraceCaseViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ContactTraceCaseSerializer

    def get_queryset(self):
        user = self.request.user
        if hasattr(user, "profile") and user.profile.is_tracer:
            return ContactTraceCase.objects.all()
        return ContactTraceCase.objects.filter(index_case=user)
