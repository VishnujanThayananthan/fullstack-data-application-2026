"""create avis

Revision ID: 7addf6463004
Revises: df2ed641c1cc
Create Date: 2026-12-19 19:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7addf6463004'
down_revision: Union[str, Sequence[str], None] = 'df2ed641c1cc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Crée la table avis : un avis par réservation, note de 1 à 5."""
    op.create_table(
        'avis',
        sa.Column('id', sa.BigInteger(), nullable=False),
        sa.Column('reservation_id', sa.BigInteger(), nullable=False),
        sa.Column('note', sa.SmallInteger(), nullable=False),
        sa.Column('commentaire', sa.String(length=500), nullable=True),
        sa.Column(
            'cree_le', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False
        ),
        sa.CheckConstraint('note BETWEEN 1 AND 5', name='ck_avis_note_1_5'),
        sa.ForeignKeyConstraint(['reservation_id'], ['reservations.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('reservation_id', name='uq_avis_reservation_id'),
    )


def downgrade() -> None:
    """Supprime la table avis (et donc les avis enregistrés)."""
    op.drop_table('avis')