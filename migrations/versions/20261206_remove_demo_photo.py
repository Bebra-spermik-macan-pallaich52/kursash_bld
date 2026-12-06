"""Удаляет ссылки на прежнюю иллюстрацию из учебных баз."""

from alembic import op
from sqlalchemy import column, table

revision = "20261206_remove_demo_photo"
down_revision = "20261127_async_profile"
branch_labels = None
depends_on = None

DEMO_PHOTO = "/media/demo/food.jpg"


def upgrade():
    ingredients = table("ingredients", column("image_url"))
    op.execute(
        ingredients.update()
        .where(ingredients.c.image_url == DEMO_PHOTO)
        .values(image_url=None)
    )

    for name in ("recipe_photos", "step_photos", "story_photos"):
        photos = table(name, column("url"))
        op.execute(photos.delete().where(photos.c.url == DEMO_PHOTO))


def downgrade():
    # Иллюстрация больше не поставляется, поэтому ссылки не восстанавливаются.
    pass
