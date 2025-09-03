from rest_framework.routers import DefaultRouter
from .views import SquadViewSet

router = DefaultRouter()
router.register("squad", SquadViewSet, basename="squads")

urlpatterns = router.urls