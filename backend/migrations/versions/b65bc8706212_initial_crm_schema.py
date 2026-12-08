"""initial crm schema

Revision ID: b65bc8706212
Revises: 
Create Date: 2026-12-08 15:03:56.667176
"""
from alembic import op
from sqlalchemy import inspect
import sqlalchemy as sa
import os


revision = 'b65bc8706212'
down_revision = None
branch_labels = None
depends_on = None

def upgrade_legacy():
    """Adopt the original ownerless leads/follow-ups schema into one explicit account."""
    email = os.getenv("LEGACY_OWNER_EMAIL", "").strip().lower()
    full_name = os.getenv("LEGACY_OWNER_NAME", "").strip()
    password = os.getenv("LEGACY_OWNER_PASSWORD", "")
    if not email or not full_name or len(password) < 10:
        raise RuntimeError("Legacy CRM upgrade requires LEGACY_OWNER_EMAIL, LEGACY_OWNER_NAME, and LEGACY_OWNER_PASSWORD (at least 10 characters).")
    bind = op.get_bind()
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column("password_hash", sa.String(256), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    from app.security import hash_password
    users = sa.table("users", sa.column("id", sa.Integer), sa.column("email", sa.String), sa.column("full_name", sa.String), sa.column("password_hash", sa.String), sa.column("created_at", sa.DateTime))
    bind.execute(users.insert().values(email=email, full_name=full_name, password_hash=hash_password(password), created_at=sa.func.current_timestamp()))
    owner_id = bind.execute(sa.select(users.c.id).where(users.c.email == email)).scalar_one()

    inspector = inspect(bind)
    unique_email_indexes = [index for index in inspector.get_indexes("leads") if index.get("unique") and index.get("column_names") == ["email"]]
    unique_email_constraints = [constraint for constraint in inspector.get_unique_constraints("leads") if constraint.get("column_names") == ["email"] and constraint.get("name")]
    op.add_column("leads", sa.Column("user_id", sa.Integer(), nullable=True))
    bind.execute(sa.text("UPDATE leads SET user_id = :owner_id"), {"owner_id": owner_id})
    if bind.dialect.name == "sqlite":
        with op.batch_alter_table("leads") as batch:
            batch.alter_column("user_id", existing_type=sa.Integer(), nullable=False)
            batch.create_foreign_key("fk_leads_user_id_users", "users", ["user_id"], ["id"], ondelete="CASCADE")
            for constraint in unique_email_constraints:
                batch.drop_constraint(constraint["name"], type_="unique")
            batch.create_unique_constraint("uq_lead_user_email", ["user_id", "email"])
    else:
        op.alter_column("leads", "user_id", nullable=False)
        op.create_foreign_key("fk_leads_user_id_users", "leads", "users", ["user_id"], ["id"], ondelete="CASCADE")
        for constraint in unique_email_constraints:
            op.drop_constraint(constraint["name"], "leads", type_="unique")
        op.create_unique_constraint("uq_lead_user_email", "leads", ["user_id", "email"])
    op.create_index("ix_leads_user_id", "leads", ["user_id"])

    for index in unique_email_indexes:
        op.drop_index(index["name"], table_name="leads")
    op.create_index("ix_leads_email", "leads", ["email"], unique=False)

    op.create_table("activities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("leads.id", ondelete="CASCADE"), nullable=False),
        sa.Column("kind", sa.String(40), nullable=False),
        sa.Column("message", sa.String(500), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_activities_lead_id", "activities", ["lead_id"])
    op.create_index("ix_activities_created_at", "activities", ["created_at"])
    op.create_table("contacts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("leads.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False), sa.Column("email", sa.String(254)),
        sa.Column("phone", sa.String(40)), sa.Column("role", sa.String(120)),
        sa.Column("created_at", sa.DateTime(), nullable=False), sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_contacts_lead_id", "contacts", ["lead_id"])
    op.create_table("notes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("leads.id", ondelete="CASCADE"), nullable=False),
        sa.Column("body", sa.Text(), nullable=False), sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_notes_lead_id", "notes", ["lead_id"])

def upgrade():
    existing = set(inspect(op.get_bind()).get_table_names())
    if "leads" in existing and "users" not in existing:
        upgrade_legacy()
        return
    # ### commands auto generated by Alembic - please adjust! ###
    op.create_table('users',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('email', sa.String(length=254), nullable=False),
    sa.Column('full_name', sa.String(length=120), nullable=False),
    sa.Column('password_hash', sa.String(length=256), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_table('leads',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=100), nullable=False),
    sa.Column('company_name', sa.String(length=150), nullable=True),
    sa.Column('email', sa.String(length=254), nullable=True),
    sa.Column('phone', sa.String(length=20), nullable=True),
    sa.Column('job_title', sa.String(length=100), nullable=True),
    sa.Column('industry', sa.String(length=100), nullable=True),
    sa.Column('source', sa.String(length=100), nullable=True),
    sa.Column('stage', sa.Enum('NEW', 'QUALIFIED', 'PROPOSAL', 'WON', 'LOST', name='leadstage'), nullable=False),
    sa.Column('priority', sa.Enum('LOW', 'MEDIUM', 'HIGH', name='leadpriority'), nullable=False),
    sa.Column('deal_value', sa.Float(), nullable=False),
    sa.Column('notes', sa.Text(), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('user_id', 'email', name='uq_lead_user_email')
    )
    op.create_index(op.f('ix_leads_email'), 'leads', ['email'], unique=False)
    op.create_index(op.f('ix_leads_id'), 'leads', ['id'], unique=False)
    op.create_index(op.f('ix_leads_user_id'), 'leads', ['user_id'], unique=False)
    op.create_table('activities',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('lead_id', sa.Integer(), nullable=False),
    sa.Column('kind', sa.String(length=40), nullable=False),
    sa.Column('message', sa.String(length=500), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_activities_created_at'), 'activities', ['created_at'], unique=False)
    op.create_index(op.f('ix_activities_lead_id'), 'activities', ['lead_id'], unique=False)
    op.create_table('contacts',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('lead_id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=120), nullable=False),
    sa.Column('email', sa.String(length=254), nullable=True),
    sa.Column('phone', sa.String(length=40), nullable=True),
    sa.Column('role', sa.String(length=120), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_contacts_lead_id'), 'contacts', ['lead_id'], unique=False)
    op.create_table('follow_ups',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('lead_id', sa.Integer(), nullable=False),
    sa.Column('title', sa.String(length=200), nullable=False),
    sa.Column('description', sa.Text(), nullable=True),
    sa.Column('due_date', sa.DateTime(timezone=True), nullable=False),
    sa.Column('status', sa.Enum('PENDING', 'IN_PROGRESS', 'COMPLETED', name='follow_up_status'), nullable=False),
    sa.Column('priority', sa.Enum('LOW', 'MEDIUM', 'HIGH', name='follow_up_priority'), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
    sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_follow_ups_due_date'), 'follow_ups', ['due_date'], unique=False)
    op.create_index(op.f('ix_follow_ups_id'), 'follow_ups', ['id'], unique=False)
    op.create_index(op.f('ix_follow_ups_lead_id'), 'follow_ups', ['lead_id'], unique=False)
    op.create_index(op.f('ix_follow_ups_priority'), 'follow_ups', ['priority'], unique=False)
    op.create_index(op.f('ix_follow_ups_status'), 'follow_ups', ['status'], unique=False)
    op.create_table('notes',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('lead_id', sa.Integer(), nullable=False),
    sa.Column('body', sa.Text(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_notes_lead_id'), 'notes', ['lead_id'], unique=False)
    # ### end Alembic commands ###

def downgrade():
    # ### commands auto generated by Alembic - please adjust! ###
    op.drop_index(op.f('ix_notes_lead_id'), table_name='notes')
    op.drop_table('notes')
    op.drop_index(op.f('ix_follow_ups_status'), table_name='follow_ups')
    op.drop_index(op.f('ix_follow_ups_priority'), table_name='follow_ups')
    op.drop_index(op.f('ix_follow_ups_lead_id'), table_name='follow_ups')
    op.drop_index(op.f('ix_follow_ups_id'), table_name='follow_ups')
    op.drop_index(op.f('ix_follow_ups_due_date'), table_name='follow_ups')
    op.drop_table('follow_ups')
    op.drop_index(op.f('ix_contacts_lead_id'), table_name='contacts')
    op.drop_table('contacts')
    op.drop_index(op.f('ix_activities_lead_id'), table_name='activities')
    op.drop_index(op.f('ix_activities_created_at'), table_name='activities')
    op.drop_table('activities')
    op.drop_index(op.f('ix_leads_user_id'), table_name='leads')
    op.drop_index(op.f('ix_leads_id'), table_name='leads')
    op.drop_index(op.f('ix_leads_email'), table_name='leads')
    op.drop_table('leads')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')
    # ### end Alembic commands ###
