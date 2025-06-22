from django.urls import path

from examples.querysets import homework_querysets


urlpatterns = [
    path('querysets/', homework_querysets, name='homework_querysets'),
]
