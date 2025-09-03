from rest_framework.routers import DefaultRouter
from .views import BoosterViewSet

router = DefaultRouter()
router.register("booster", BoosterViewSet, basename="boosters")

urlpatterns = router.urls