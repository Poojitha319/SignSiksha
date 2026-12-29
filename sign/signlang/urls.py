from django.urls import path
from .views import *

urlpatterns = [
    path('api/alphabet/<str:letter>/', AlphabetAPIView.as_view(), name='alphabet'),
    path('api/number/<int:number>/', NumberAPIView.as_view(), name='number'),
    path('api/word/<str:word>/', WordAPIView.as_view(), name='word'),
    path('api/maths/', MathExerciseAPIView.as_view(), name='maths'),
    path('api/science/', ScienceLessonAPIView.as_view(), name='science'),
    path('api/progress/<int:student_id>/', LearningProgressAPIView.as_view(), name='progress'),
    path('api/predict/', SignPredictView.as_view(), name='predict'),
    path('media/upload-video/', VideoUploadView.as_view(), name='upload-video'),
    path('media/videos/', VideoListView.as_view(), name='video_list'),
    path('media/videos/<int:pk>/', VideoDetailView.as_view(), name='video_detail'),
]
