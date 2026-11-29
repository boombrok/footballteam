from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.staticfiles.storage import staticfiles_storage
from django.urls import include, path
from django.views.generic import RedirectView


class FaviconRedirectView(RedirectView):
    permanent = False

    def get_redirect_url(self, *args, **kwargs):
        return staticfiles_storage.url("img/logo.png")


urlpatterns = [
    path("favicon.ico", FaviconRedirectView.as_view()),
    path("admin/", admin.site.urls),
    path("", include("club.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
