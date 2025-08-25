"""create question_logs table

Revision ID: e92d1e2ce922
Revises: 277d04ef3720
Create Date: 2025-08-25 10:09:38.310669

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e92d1e2ce922'
down_revision: Union[str, None] = '277d04ef3720'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'question_logs',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('question', sa.String, nullable=False),
        sa.Column('answer', sa.String, nullable=False),
        sa.Column('latency_ms', sa.Float, nullable=False),
        sa.Column('created_at', sa.String, nullable=False)
    )


def downgrade() -> None:
    op.drop_table('question_logs')