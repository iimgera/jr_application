"""attachment enum

Revision ID: 1342d22d318f
Revises: 36038755440a
Create Date: 2025-11-26 11:52:09.293596
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '1342d22d318f'
down_revision: Union[str, None] = '36038755440a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

attachment_enum = sa.Enum(
    'copy_of_diploma',
    'archive_report_from_university',
    'copy_if_certificate',
    'copy_of_academic_degree',
    'copy_of_reward',
    name='attachmentenum'
)


def upgrade() -> None:
    attachment_enum.create(op.get_bind(), checkfirst=True)

    op.add_column('attachment', sa.Column('attachment_type', attachment_enum, nullable=True))

    op.drop_column('attachment', 'attachment_type_id')


def downgrade() -> None:
    op.drop_column('attachment', 'attachment_type')

    attachment_enum.drop(op.get_bind(), checkfirst=True)

    op.add_column('attachment', sa.Column('attachment_type_id', sa.INTEGER(), autoincrement=False, nullable=True))
