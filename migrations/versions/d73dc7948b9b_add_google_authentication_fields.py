
"""Add Google authentication fields

Revision ID: d73dc7948b9b
Revises: ed75b1df7753
"""

from alembic import op
import sqlalchemy as sa


revision = 'd73dc7948b9b'
down_revision = 'ed75b1df7753'
branch_labels = None
depends_on = None


def upgrade():

    # Add new columns
    op.add_column(
        'users',
        sa.Column('full_name', sa.String(length=150), nullable=True)
    )

    op.add_column(
        'users',
        sa.Column('google_sub', sa.String(length=255), nullable=True)
    )

    # Initially allow NULL for existing users
    op.add_column(
        'users',
        sa.Column('email_verified', sa.Boolean(), nullable=True)
    )

    # Set existing users to not verified
    op.execute(
        "UPDATE users SET email_verified = FALSE "
        "WHERE email_verified IS NULL"
    )

    # Now make the column required
    op.alter_column(
        'users',
        'email_verified',
        existing_type=sa.Boolean(),
        nullable=False
    )

    # Allow Google-only users to have no password
    op.alter_column(
        'users',
        'password_hash',
        existing_type=sa.VARCHAR(length=255),
        nullable=True
    )

    # Add unique constraints
    op.create_unique_constraint(
        'uq_users_username',
        'users',
        ['username']
    )

    op.create_unique_constraint(
        'uq_users_google_sub',
        'users',
        ['google_sub']
    )


def downgrade():

    op.drop_constraint(
        'uq_users_google_sub',
        'users',
        type_='unique'
    )

    op.drop_constraint(
        'uq_users_username',
        'users',
        type_='unique'
    )

    op.alter_column(
        'users',
        'password_hash',
        existing_type=sa.VARCHAR(length=255),
        nullable=False
    )

    op.drop_column('users', 'email_verified')
    op.drop_column('users', 'google_sub')
    op.drop_column('users', 'full_name')
