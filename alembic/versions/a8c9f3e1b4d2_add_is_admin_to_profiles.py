"""add_is_admin_to_profiles

Revision ID: a8c9f3e1b4d2
Revises: f7f772f69070
Create Date: 2025-10-09 14:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a8c9f3e1b4d2'
down_revision: Union[str, None] = 'f7f772f69070'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add is_admin column to profiles table
    op.add_column('profiles', sa.Column('is_admin', sa.Boolean(), nullable=False, server_default='0'))


def downgrade() -> None:
    # Remove is_admin column from profiles table
    op.drop_column('profiles', 'is_admin')
