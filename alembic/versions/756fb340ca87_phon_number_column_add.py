"""phon number column add

Revision ID: 756fb340ca87
Revises: 
Create Date: 2026-12-22 10:37:13.340954

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '756fb340ca87'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('users', sa.Column('phon_number', sa.String(20), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    pass
