from django.contrib import admin

from .models import IsolationPeriod, IsolationSupportPayment

admin.site.register(IsolationPeriod)
admin.site.register(IsolationSupportPayment)
