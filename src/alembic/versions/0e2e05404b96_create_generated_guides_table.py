"""create generated_guides table

Revision ID: 0e2e05404b96
Revises: e92d1e2ce922
Create Date: 2025-08-25 10:09:38.950247

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0e2e05404b96'
down_revision: Union[str, None] = 'e92d1e2ce922'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'generated_guides',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('concepts', sa.String, nullable=False),
        sa.Column('content', sa.String, nullable=False),
        sa.Column('created_at', sa.String, nullable=False)
    )


def downgrade() -> None:
    op.drop_table('generated_guides')