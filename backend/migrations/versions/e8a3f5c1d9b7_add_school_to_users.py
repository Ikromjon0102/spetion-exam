"""add school_id to users (school admins / teacher home school)

Revision ID: e8a3f5c1d9b7
Revises: d6e1a9c3f7b2
Create Date: 2026-11-29 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e8a3f5c1d9b7'
down_revision: Union[str, None] = 'd6e1a9c3f7b2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('users', sa.Column('school_id', sa.Integer(), sa.ForeignKey('schools.id'), nullable=True))
    op.create_index('ix_users_school_id', 'users', ['school_id'])


def downgrade() -> None:
    op.drop_index('ix_users_school_id', table_name='users')
    op.drop_column('users', 'school_id')
