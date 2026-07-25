"""Model factories. Keeps tests focused on the one field they actually assert."""

import factory
from django.contrib.auth import get_user_model

from apps.comparisons.models import Comparison, ComparisonMovie
from apps.watchlist.models import Watchlist

User = get_user_model()


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
        skip_postgeneration_save = True

    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.Sequence(lambda n: f"user{n}@example.com")
    is_verified = True

    @factory.post_generation
    def password(obj, create, extracted, **kwargs):
        obj.set_password(extracted or "Testpass1!")

        if create:
            obj.save()


class WatchlistFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Watchlist

    user = factory.SubFactory(UserFactory)
    tmdb_movie_id = factory.Sequence(lambda n: 1000 + n)


class ComparisonFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Comparison

    user = factory.SubFactory(UserFactory)
    title = factory.Sequence(lambda n: f"Comparison {n}")


class ComparisonMovieFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ComparisonMovie

    comparison = factory.SubFactory(ComparisonFactory)
    tmdb_movie_id = factory.Sequence(lambda n: 2000 + n)
