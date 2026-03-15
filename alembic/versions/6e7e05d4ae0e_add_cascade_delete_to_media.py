"""Add cascade delete to media

Revision ID: 6e7e05d4ae0e
Revises: 5a105a1e0ff9
Create Date: 2025-03-10 14:40:56.295382

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6e7e05d4ae0e'
down_revision: Union[str, None] = '5a105a1e0ff9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Удаляем старое ограничение внешнего ключа
    op.drop_constraint('media_tweet_id_fkey', 'media', type_='foreignkey')
    
    # Создаем новое с каскадным удалением
    op.create_foreign_key(
        'media_tweet_id_fkey',
        'media',
        'tweets',
        ['tweet_id'],
        ['id'],
        ondelete='CASCADE'
    )


def downgrade() -> None:
    # Возвращаем оригинальное ограничение
    op.drop_constraint('media_tweet_id_fkey', 'media', type_='foreignkey')
    op.create_foreign_key(
        'media_tweet_id_fkey',
        'media',
        'tweets',
        ['tweet_id'],
        ['id']
    )
