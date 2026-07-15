from django.contrib import admin

from .models import CloseContact, ContactTraceCase

admin.site.register(ContactTraceCase)
admin.site.register(CloseContact)
