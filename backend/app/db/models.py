from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Date, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.datetime_utils import utc_now
from app.db.session import Base

PHASE_TITLES = {
    1: "Scelta della prestazione erogata da sottomettere a valutazione partecipativa",
    2: "Mapping degli stakeholders",
    3: "Focus group con gli stakeholders",
    4: "Implementazione dei miglioramenti delle criticità emersi dagli incontri",
    5: "Customer satisfaction"
}

class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, index=True)
    year = Column(Integer, unique=True, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    is_active = Column(Boolean, default=True)
    is_suspended = Column(Boolean, default=False)
    notes_guidelines = Column(Text, nullable=True)

    evaluations = relationship("Evaluation", back_populates="campaign", cascade="all, delete-orphan")

class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    email_contact = Column(String(255), nullable=True)

    users = relationship("User", back_populates="department")
    evaluations = relationship("Evaluation", back_populates="department")

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)  # "COORDINATORE" or "REFERENTE"
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    phone = Column(String(50), nullable=True)
    job_title = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=utc_now)

    department = relationship("Department", back_populates="users")
    notes = relationship("CoordinationNote", back_populates="author")
    activities = relationship("ActivityLog", back_populates="user")

class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    service_name = Column(String(255), default="")
    service_description = Column(Text, default="")
    status = Column(String(50), default="NON_AVVIATA")  # "NON_AVVIATA", "IN_CORSO", "COMPLETATA", "TRASMESSO"
    progress_percentage = Column(Integer, default=0)
    final_report = Column(Text, nullable=True)
    is_submitted = Column(Boolean, default=False)
    submitted_at = Column(DateTime, nullable=True)
    submitted_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    is_service_confirmed = Column(Boolean, default=False)
    service_confirmed_at = Column(DateTime, nullable=True)
    service_confirmed_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    service_confirmed_by = relationship("User", foreign_keys=[service_confirmed_by_user_id])

    campaign = relationship("Campaign", back_populates="evaluations")
    department = relationship("Department", back_populates="evaluations")
    phases = relationship("EvaluationPhase", back_populates="evaluation", cascade="all, delete-orphan", order_by="EvaluationPhase.phase_number")
    notes = relationship("CoordinationNote", back_populates="evaluation", cascade="all, delete-orphan", order_by="CoordinationNote.created_at.desc()")
    activities = relationship("ActivityLog", back_populates="evaluation", cascade="all, delete-orphan", order_by="ActivityLog.created_at.desc()")
    attachments = relationship("EvaluationAttachment", back_populates="evaluation", cascade="all, delete-orphan", order_by="EvaluationAttachment.created_at.desc()")

    def recalculate_progress(self):
        if self.is_submitted:
            self.status = "TRASMESSO"
            self.progress_percentage = 100
            return

        if not self.phases:
            self.progress_percentage = 0
            self.status = "NON_AVVIATA"
            return
        
        # Each phase gives up to 20%
        # COMPLETATA = 20%, IN_CORSO = 10%, NON_AVVIATA = 0%
        total = 0
        all_completed = True
        any_in_progress = False

        for phase in self.phases:
            if phase.status == "COMPLETATA":
                total += 20
                any_in_progress = True
            elif phase.status == "IN_CORSO":
                total += 10
                all_completed = False
                any_in_progress = True
            else:
                all_completed = False

        self.progress_percentage = total
        if all_completed and len(self.phases) == 5:
            self.status = "COMPLETATA"
        elif any_in_progress or (self.service_name and self.service_name.strip()):
            self.status = "IN_CORSO"
        else:
            self.status = "NON_AVVIATA"

class EvaluationPhase(Base):
    __tablename__ = "evaluation_phases"

    id = Column(Integer, primary_key=True, index=True)
    evaluation_id = Column(Integer, ForeignKey("evaluations.id"), nullable=False)
    phase_number = Column(Integer, nullable=False)  # 1 to 5
    phase_title = Column(String(255), nullable=False)
    content = Column(Text, default="")
    status = Column(String(50), default="NON_AVVIATA")  # "NON_AVVIATA", "IN_CORSO", "COMPLETATA"
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    updated_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    evaluation = relationship("Evaluation", back_populates="phases")

class CoordinationNote(Base):
    __tablename__ = "coordination_notes"

    id = Column(Integer, primary_key=True, index=True)
    evaluation_id = Column(Integer, ForeignKey("evaluations.id"), nullable=False)
    phase_number = Column(Integer, nullable=True)  # 1 to 5, or None for general
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utc_now)

    evaluation = relationship("Evaluation", back_populates="notes")
    author = relationship("User", back_populates="notes")

class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=True)
    evaluation_id = Column(Integer, ForeignKey("evaluations.id"), nullable=True)
    department_name = Column(String(255), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    user_name = Column(String(255), nullable=False)
    action_type = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=utc_now)

    campaign = relationship("Campaign")
    evaluation = relationship("Evaluation", back_populates="activities")
    user = relationship("User", back_populates="activities")

class SupportTicket(Base):
    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True, index=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category = Column(String(100), default="TECNICO")  # TECNICO, METODOLOGICO, ACCESSO, ALTRO
    priority = Column(String(50), default="NORMALE")   # BASSA, NORMALE, URGENTE
    phase_number = Column(Integer, nullable=True)     # 1 to 5, or None
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(50), nullable=True)
    status = Column(String(50), default="APERTA")      # APERTA, IN_GESTIONE, RISOLTA
    resolution_notes = Column(Text, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    resolved_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=utc_now)

    department = relationship("Department")
    user = relationship("User", foreign_keys=[user_id])
    resolved_by = relationship("User", foreign_keys=[resolved_by_id])

class EvaluationAttachment(Base):
    __tablename__ = "evaluation_attachments"

    id = Column(Integer, primary_key=True, index=True)
    evaluation_id = Column(Integer, ForeignKey("evaluations.id"), nullable=False)
    phase_number = Column(Integer, nullable=False)  # 1 to 5
    file_path = Column(String(500), nullable=False)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)
    content_type = Column(String(100), nullable=False)
    uploaded_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=utc_now)

    evaluation = relationship("Evaluation", back_populates="attachments")
    uploaded_by = relationship("User")


class CommunicationTemplate(Base):
    __tablename__ = "communication_templates"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(100), unique=True, nullable=True)  # PRESTAZIONE_SCELTA, TERMINE_ULTIMO, ATTIVAZIONE_QUESTIONARI
    title = Column(String(255), nullable=False)
    category = Column(String(100), default="GENERALE")  # FASE_1, FASE_5, SCADENZE, GENERALE
    subject = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)
    is_default = Column(Boolean, default=False)
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    created_by = relationship("User", foreign_keys=[created_by_user_id])


class BugReport(Base):
    __tablename__ = "bug_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    page_url = Column(String(255), nullable=True)
    severity = Column(String(50), default="MEDIA")  # BASSA, MEDIA, ALTA, CRITICA
    browser_info = Column(String(255), nullable=True)
    status = Column(String(50), default="SEGNALATO")  # SEGNALATO, IN_ANALISI, RISOLTO
    developer_notes = Column(Text, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=utc_now)

    user = relationship("User", foreign_keys=[user_id])


