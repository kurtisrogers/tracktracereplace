from django.contrib import admin

from .models import TestBooking, TestResult, TestSite

admin.site.register(TestSite)
admin.site.register(TestBooking)
admin.site.register(TestResult)
