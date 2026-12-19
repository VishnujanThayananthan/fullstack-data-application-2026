"""Ajoute une catégorie aux objets."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, Sequence[str], None] = '7addf6463004'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'items',
        sa.Column('categorie', sa.String(length=20), server_default='autre', nullable=False),
    )
    op.create_check_constraint(
        'ck_items_categorie_valide',
        'items',
        "categorie IN ('bricolage', 'sport', 'high-tech', 'cuisine', 'jardin', 'autre')",
    )


def downgrade() -> None:
    op.drop_constraint('ck_items_categorie_valide', 'items', type_='check')
    op.drop_column('items', 'categorie')
