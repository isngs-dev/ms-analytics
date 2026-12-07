"""only the month tabs feed the dashboard

Revision ID: 0010
Revises: 0009
Create Date: 2026-12-07 12:00:00.000000

Data fix only (no schema change). The editors work in the month tabs (October / November / December ...) of each
workbook; every other tab (Escalation, Rework, Client Feedbacks, Incomplete ...) is no longer turned into forms,
escalations or rework. What those tabs had loaded earlier is soft-deleted (deleted_at), and the escalations now come
from the month tabs' own Client Escalation column only (services/form_escalations.py, run at the end of every sync).
Reversible by hand: clear deleted_at on the rows and put the tab rules back.
"""
from alembic import op

revision = '0010'
down_revision = '0009'
branch_labels = None
depends_on = None


def upgrade() -> None:
    q = op.get_bind().exec_driver_sql
    q("UPDATE sheet_rule SET kind = 'reference', include = false WHERE kind IN ('rework', 'escalation')")
    esc = q("UPDATE escalations SET deleted_at = now() "
            "WHERE deleted_at IS NULL AND COALESCE(extra ->> 'origin', '') <> 'form_column'").rowcount
    rw = q("UPDATE rework SET deleted_at = now() WHERE deleted_at IS NULL").rowcount
    frm = q("UPDATE forms SET deleted_at = now() WHERE deleted_at IS NULL AND source_sheet_id IN "
            "(SELECT id FROM src_sheet WHERE kind = 'supplementary')").rowcount
    q("UPDATE src_sheet SET kind = 'reference', include = false WHERE kind IN ('rework', 'escalation', 'supplementary')")
    print(f"0010: {esc} escalation row(s), {rw} rework row(s) and {frm} form(s) from non-month tabs removed")


def downgrade() -> None:
    pass
