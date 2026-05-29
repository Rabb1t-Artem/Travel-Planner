from rest_framework import viewsets, mixins, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
import django_filters

from .models import TravelProject, ProjectPlace
from .serializers import (
    TravelProjectSerializer,
    TravelProjectListSerializer,
    CreateProjectSerializer,
    UpdateProjectSerializer,
    ProjectPlaceSerializer,
    AddPlaceSerializer,
    UpdatePlaceSerializer,
)


class ProjectFilter(django_filters.FilterSet):
    is_completed = django_filters.BooleanFilter()
    start_date_from = django_filters.DateFilter(field_name='start_date', lookup_expr='gte')
    start_date_to = django_filters.DateFilter(field_name='start_date', lookup_expr='lte')

    class Meta:
        model = TravelProject
        fields = ['is_completed']


class TravelProjectViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = ProjectFilter
    ordering_fields = ['created_at', 'start_date', 'name']

    def get_queryset(self):
        return TravelProject.objects.filter(owner=self.request.user).prefetch_related('places')

    def get_serializer_class(self):
        if self.action == 'create':
            return CreateProjectSerializer
        if self.action in ('update', 'partial_update'):
            return UpdateProjectSerializer
        if self.action == 'list':
            return TravelProjectListSerializer
        return TravelProjectSerializer

    def create(self, request, *args, **kwargs):
        serializer = CreateProjectSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        project = serializer.save()
        return Response(TravelProjectSerializer(project).data, status=status.HTTP_201_CREATED)

    def destroy(self, request, *args, **kwargs):
        project = self.get_object()
        if project.places.filter(is_visited=True).exists():
            return Response(
                {'detail': 'Cannot delete a project that has visited places.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        project.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProjectPlaceViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticated]

    def get_project(self):
        return TravelProject.objects.filter(
            pk=self.kwargs['project_pk'], owner=self.request.user
        ).first()

    def get_queryset(self):
        project = self.get_project()
        if project is None:
            return ProjectPlace.objects.none()
        return project.places.all()

    def get_serializer_class(self):
        if self.action == 'create':
            return AddPlaceSerializer
        if self.action in ('update', 'partial_update'):
            return UpdatePlaceSerializer
        return ProjectPlaceSerializer

    def create(self, request, *args, **kwargs):
        project = self.get_project()
        if project is None:
            return Response({'detail': 'Project not found.'}, status=status.HTTP_404_NOT_FOUND)

        if project.places.count() >= 10:
            return Response(
                {'detail': 'A project can have at most 10 places.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = AddPlaceSerializer(data=request.data, context={'project': project, 'request': request})
        serializer.is_valid(raise_exception=True)

        external_id = serializer.validated_data['external_id']
        if project.places.filter(external_id=external_id).exists():
            return Response(
                {'detail': 'This place is already in the project.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        place = serializer.save()
        return Response(ProjectPlaceSerializer(place).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        place = self.get_object()
        serializer = UpdatePlaceSerializer(place, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        place = serializer.save()
        place.project.refresh_completion()
        return Response(ProjectPlaceSerializer(place).data)

