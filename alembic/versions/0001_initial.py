"""Начальная схема каталога рецептов."""

from alembic import context, op
from alembic.autogenerate import compare_metadata
import sqlalchemy as sa

revision = "0001"
down_revision = None


def initial_schema():
    schema = sa.MetaData()

    sa.Table(
        "categories",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    sa.Table(
        "recipes",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("servings", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("servings > 0", name="ck_recipe_servings"),
        sa.PrimaryKeyConstraint("id"),
    )
    sa.Index("ix_recipes_title", schema.tables["recipes"].c.title)
    sa.Table(
        "units",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("symbol", sa.String(length=20), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    sa.Table(
        "users",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("username", sa.String(length=80), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("password_hash", sa.String(length=300), nullable=False),
        sa.Column("role", sa.String(length=10), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("last_name", sa.String(length=50), server_default="", nullable=False),
        sa.Column(
            "first_name", sa.String(length=50), server_default="", nullable=False
        ),
        sa.Column(
            "patronymic", sa.String(length=60), server_default="", nullable=False
        ),
        sa.CheckConstraint("role IN ('user', 'admin')", name="ck_user_role"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
        sa.UniqueConstraint("username"),
    )
    sa.Table(
        "auth_sessions",
        schema,
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    sa.Index("ix_auth_sessions_user_id", schema.tables["auth_sessions"].c.user_id)
    sa.Table(
        "ingredients",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("base_unit_id", sa.Integer(), nullable=False),
        sa.Column("image_url", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["base_unit_id"],
            ["units.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    sa.Table(
        "recipe_categories",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("recipe_id", sa.Integer(), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["category_id"], ["categories.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["recipe_id"], ["recipes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("recipe_id", "category_id", name="uq_recipe_category"),
    )
    sa.Index(
        "ix_recipe_categories_category_id",
        schema.tables["recipe_categories"].c.category_id,
    )
    sa.Index(
        "ix_recipe_categories_recipe_id", schema.tables["recipe_categories"].c.recipe_id
    )
    sa.Table(
        "recipe_photos",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("recipe_id", sa.Integer(), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(["recipe_id"], ["recipes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    sa.Index("ix_recipe_photos_recipe_id", schema.tables["recipe_photos"].c.recipe_id)
    sa.Table(
        "recipe_steps",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("recipe_id", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("action", sa.Text(), nullable=False),
        sa.Column(
            "duration_minutes", sa.Numeric(precision=12, scale=3), nullable=False
        ),
        sa.CheckConstraint("duration_minutes >= 0", name="ck_step_duration"),
        sa.CheckConstraint("position > 0", name="ck_step_position"),
        sa.ForeignKeyConstraint(["recipe_id"], ["recipes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("recipe_id", "position", name="uq_recipe_step_position"),
    )
    sa.Index("ix_recipe_steps_recipe_id", schema.tables["recipe_steps"].c.recipe_id)
    sa.Table(
        "reviews",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("recipe_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("rating", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=12), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')", name="ck_review_status"
        ),
        sa.CheckConstraint("rating >= 0 AND rating <= 10", name="ck_review_rating"),
        sa.ForeignKeyConstraint(["recipe_id"], ["recipes.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    sa.Index("ix_reviews_recipe_id", schema.tables["reviews"].c.recipe_id)
    sa.Index("ix_reviews_status", schema.tables["reviews"].c.status)
    sa.Table(
        "stories",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("recipe_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["recipe_id"], ["recipes.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    sa.Index("ix_stories_recipe_id", schema.tables["stories"].c.recipe_id)
    sa.Table(
        "conversions",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ingredient_id", sa.Integer(), nullable=False),
        sa.Column("unit_id", sa.Integer(), nullable=False),
        sa.Column("factor", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.CheckConstraint("factor > 0", name="ck_conversion_positive"),
        sa.ForeignKeyConstraint(
            ["ingredient_id"], ["ingredients.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["unit_id"],
            ["units.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "ingredient_id", "unit_id", name="uq_conversion_ingredient_unit"
        ),
    )
    sa.Index(
        "ix_conversions_ingredient_id", schema.tables["conversions"].c.ingredient_id
    )
    sa.Table(
        "ingredient_prices",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ingredient_id", sa.Integer(), nullable=False),
        sa.Column("amount", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("unit_id", sa.Integer(), nullable=False),
        sa.Column(
            "effective_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("amount >= 0", name="ck_price_amount"),
        sa.CheckConstraint("quantity > 0", name="ck_price_quantity"),
        sa.ForeignKeyConstraint(
            ["ingredient_id"], ["ingredients.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["unit_id"],
            ["units.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    sa.Index(
        "ix_ingredient_prices_effective_at",
        schema.tables["ingredient_prices"].c.effective_at,
    )
    sa.Index(
        "ix_ingredient_prices_ingredient_id",
        schema.tables["ingredient_prices"].c.ingredient_id,
    )
    sa.Table(
        "recipe_ingredients",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("recipe_id", sa.Integer(), nullable=False),
        sa.Column("ingredient_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("unit_id", sa.Integer(), nullable=False),
        sa.Column("optional", sa.Boolean(), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_recipe_ingredient_quantity"),
        sa.ForeignKeyConstraint(
            ["ingredient_id"],
            ["ingredients.id"],
        ),
        sa.ForeignKeyConstraint(["recipe_id"], ["recipes.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["unit_id"],
            ["units.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("recipe_id", "ingredient_id", name="uq_recipe_ingredient"),
    )
    sa.Index(
        "ix_recipe_ingredients_recipe_id",
        schema.tables["recipe_ingredients"].c.recipe_id,
    )
    sa.Table(
        "step_ingredients",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("step_id", sa.Integer(), nullable=False),
        sa.Column("ingredient_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("unit_id", sa.Integer(), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_step_ingredient_quantity"),
        sa.ForeignKeyConstraint(
            ["ingredient_id"],
            ["ingredients.id"],
        ),
        sa.ForeignKeyConstraint(["step_id"], ["recipe_steps.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["unit_id"],
            ["units.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("step_id", "ingredient_id", name="uq_step_ingredient"),
    )
    sa.Index("ix_step_ingredients_step_id", schema.tables["step_ingredients"].c.step_id)
    sa.Table(
        "step_photos",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("step_id", sa.Integer(), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(["step_id"], ["recipe_steps.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    sa.Index("ix_step_photos_step_id", schema.tables["step_photos"].c.step_id)
    sa.Table(
        "step_predecessors",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("step_id", sa.Integer(), nullable=False),
        sa.Column("predecessor_id", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "step_id != predecessor_id", name="ck_step_no_self_dependency"
        ),
        sa.ForeignKeyConstraint(
            ["predecessor_id"], ["recipe_steps.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["step_id"], ["recipe_steps.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("step_id", "predecessor_id", name="uq_step_predecessor"),
    )
    sa.Index(
        "ix_step_predecessors_step_id", schema.tables["step_predecessors"].c.step_id
    )
    sa.Table(
        "story_photos",
        schema,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("story_id", sa.Integer(), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(["story_id"], ["stories.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    sa.Index("ix_story_photos_story_id", schema.tables["story_photos"].c.story_id)
    return schema


def upgrade():
    schema = initial_schema()
    connection = op.get_bind()
    if not context.is_offline_mode():
        existing = set(sa.inspect(connection).get_table_names())
        if existing.intersection(schema.tables):
            if compare_metadata(op.get_context(), schema):
                raise RuntimeError(
                    "Структура существующей базы отличается от версии 0001. "
                    "Проверьте DATABASE_URL и схему таблиц. Данные не изменены."
                )
            return
    schema.create_all(connection, checkfirst=False)


def downgrade():
    initial_schema().drop_all(op.get_bind(), checkfirst=False)
