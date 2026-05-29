from rest_framework_nested import routers
from rest_framework.routers import DefaultRouter
from .views import TravelProjectViewSet, ProjectPlaceViewSet

router = DefaultRouter()
router.register('projects', TravelProjectViewSet, basename='project')

projects_router = routers.NestedDefaultRouter(router, 'projects', lookup='project')
projects_router.register('places', ProjectPlaceViewSet, basename='project-place')

urlpatterns = router.urls + projects_router.urls
