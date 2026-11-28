"""add role to user

Revision ID: e0610dcdec03
Revises: 90e811cd8a83
Create Date: 2026-11-19 06:04:57.818332

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'e0610dcdec03'
down_revision = '90e811cd8a83'
branch_labels = None
depends_on = None



def upgrade():
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "role",
                sa.String(length=20),
                nullable=False,
                server_default="user"
            )
        )


def downgrade():
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_column("role")
