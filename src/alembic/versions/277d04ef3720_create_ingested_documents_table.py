"""create ingested_documents table

Revision ID: 277d04ef3720
Revises: 
Create Date: 2025-08-25 10:09:37.713895

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '277d04ef3720'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'ingested_documents',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('file_name', sa.String, nullable=False),
        sa.Column('chunks', sa.Integer, nullable=False),
        sa.Column('created_at', sa.String, nullable=False)
    )


def downgrade() -> None:
    op.drop_table('ingested_documents')