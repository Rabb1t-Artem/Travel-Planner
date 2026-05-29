from rest_framework import serializers
from .models import TravelProject, ProjectPlace
from . import art_client

MAX_PLACES = 10


class ProjectPlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPlace
        fields = ['id', 'external_id', 'title', 'artist', 'image_url', 'notes', 'is_visited', 'added_at', 'updated_at']
        read_only_fields = ['id', 'title', 'artist', 'image_url', 'added_at', 'updated_at']


class AddPlaceSerializer(serializers.Serializer):
    external_id = serializers.IntegerField()
    notes = serializers.CharField(required=False, allow_blank=True, default='')

    def validate_external_id(self, value):
        artwork = art_client.get_artwork(value)
        if artwork is None:
            raise serializers.ValidationError(f'Artwork {value} not found in Art Institute API.')
        self._artwork = artwork
        return value

    def create(self, validated_data):
        project = self.context['project']
        artwork = getattr(self, '_artwork', None) or art_client.get_artwork(validated_data['external_id'])
        return ProjectPlace.objects.create(
            project=project,
            external_id=validated_data['external_id'],
            title=artwork['title'],
            artist=artwork['artist'],
            image_url=artwork['image_url'],
            notes=validated_data.get('notes', ''),
        )


class UpdatePlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPlace
        fields = ['notes', 'is_visited']


class PlaceInputSerializer(serializers.Serializer):
    external_id = serializers.IntegerField()
    notes = serializers.CharField(required=False, allow_blank=True, default='')


class TravelProjectSerializer(serializers.ModelSerializer):
    places = ProjectPlaceSerializer(many=True, read_only=True)
    places_count = serializers.IntegerField(source='places.count', read_only=True)

    class Meta:
        model = TravelProject
        fields = ['id', 'name', 'description', 'start_date', 'is_completed', 'places_count', 'places', 'created_at', 'updated_at']
        read_only_fields = ['id', 'is_completed', 'created_at', 'updated_at']


class TravelProjectListSerializer(serializers.ModelSerializer):
    places_count = serializers.IntegerField(source='places.count', read_only=True)

    class Meta:
        model = TravelProject
        fields = ['id', 'name', 'description', 'start_date', 'is_completed', 'places_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'is_completed', 'created_at', 'updated_at']


class CreateProjectSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True, default='')
    start_date = serializers.DateField(required=False, allow_null=True)
    places = PlaceInputSerializer(many=True, required=True)

    def validate_places(self, value):
        if len(value) < 1:
            raise serializers.ValidationError('A project must have at least 1 place.')
        if len(value) > MAX_PLACES:
            raise serializers.ValidationError(f'A project can have at most {MAX_PLACES} places.')
        ids = [p['external_id'] for p in value]
        if len(ids) != len(set(ids)):
            raise serializers.ValidationError('Duplicate external_id in places list.')
        return value

    def create(self, validated_data):
        places_data = validated_data.pop('places', [])
        request = self.context['request']
        project = TravelProject.objects.create(owner=request.user, **validated_data)
        for place_data in places_data:
            artwork = art_client.get_artwork(place_data['external_id'])
            if artwork is None:
                project.delete()
                raise serializers.ValidationError(
                    {'places': f"Artwork {place_data['external_id']} not found in Art Institute API."}
                )
            ProjectPlace.objects.create(
                project=project,
                external_id=place_data['external_id'],
                title=artwork['title'],
                artist=artwork['artist'],
                image_url=artwork['image_url'],
                notes=place_data.get('notes', ''),
            )
        return project


class UpdateProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = TravelProject
        fields = ['name', 'description', 'start_date']
