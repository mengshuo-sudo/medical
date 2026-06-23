from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TimestampMixin:
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class SoftDeleteMixin:
    is_delete: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class SysUser(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "sys_user"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(64), nullable=False)
    real_name: Mapped[str] = mapped_column(String(50), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    phone: Mapped[str] = mapped_column(String(11), unique=True, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="enabled", nullable=False)
    doctor_id: Mapped[int | None] = mapped_column(ForeignKey("doctor.id"), nullable=True)
    binding_status: Mapped[str] = mapped_column(String(20), default="bound", nullable=False)


class Patient(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "patient"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    creator_doctor_id: Mapped[int | None] = mapped_column(ForeignKey("doctor.id"), nullable=True)
    responsible_doctor_id: Mapped[int | None] = mapped_column(ForeignKey("doctor.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    gender: Mapped[str] = mapped_column(String(10), nullable=False)
    id_card: Mapped[str] = mapped_column(String(18), unique=True, nullable=False)
    phone: Mapped[str] = mapped_column(String(11), unique=True, nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)

    histories: Mapped[list["PatientHistory"]] = relationship(back_populates="patient")
    history_cases: Mapped[list["PatientHistoryCase"]] = relationship(back_populates="patient")
    history_files: Mapped[list["PatientHistoryFile"]] = relationship(back_populates="patient")
    medical_records: Mapped[list["MedicalRecord"]] = relationship(back_populates="patient")
    bills: Mapped[list["Bill"]] = relationship(back_populates="patient")


class PatientHistory(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "patient_history"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient.id"), nullable=False)
    allergy: Mapped[str] = mapped_column(Text, default="", nullable=False)
    past_illness: Mapped[str] = mapped_column(Text, default="", nullable=False)

    patient: Mapped["Patient"] = relationship(back_populates="histories")


class PatientHistoryCase(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "patient_history_case"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient.id"), nullable=False)
    visit_date: Mapped[date] = mapped_column(Date, nullable=False)
    hospital: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    department: Mapped[str] = mapped_column(String(50), default="", nullable=False)
    doctor_name: Mapped[str] = mapped_column(String(50), default="", nullable=False)
    diagnosis: Mapped[str] = mapped_column(Text, default="", nullable=False)
    treatment: Mapped[str] = mapped_column(Text, default="", nullable=False)
    medicine: Mapped[str] = mapped_column(Text, default="", nullable=False)
    note: Mapped[str] = mapped_column(Text, default="", nullable=False)

    patient: Mapped["Patient"] = relationship(back_populates="history_cases")


class PatientHistoryFile(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "patient_history_file"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient.id"), nullable=False)
    original_name: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_name: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    size: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    category: Mapped[str] = mapped_column(String(50), default="", nullable=False)
    remark: Mapped[str] = mapped_column(String(255), default="", nullable=False)

    patient: Mapped["Patient"] = relationship(back_populates="history_files")


class Doctor(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "doctor"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("sys_user.id"), nullable=True)
    real_name: Mapped[str] = mapped_column(String(50), nullable=False)
    department: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(50), nullable=False)
    phone: Mapped[str] = mapped_column(String(11), unique=True, nullable=False)
    work_year: Mapped[int] = mapped_column(Integer, nullable=False)

    schedules: Mapped[list["DoctorSchedule"]] = relationship(back_populates="doctor")
    medical_records: Mapped[list["MedicalRecord"]] = relationship(back_populates="doctor")


class DoctorSchedule(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "doctor_schedule"
    __table_args__ = (
        UniqueConstraint(
            "doctor_id",
            "duty_date",
            "duty_period",
            "is_delete",
            name="uq_doctor_schedule_doctor_date_period_del",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctor.id"), nullable=False)
    duty_date: Mapped[date] = mapped_column(Date, nullable=False)
    duty_period: Mapped[str] = mapped_column(String(20), nullable=False)
    room: Mapped[str] = mapped_column(String(30), nullable=False)

    doctor: Mapped["Doctor"] = relationship(back_populates="schedules")

    @property
    def doctor_name(self) -> str:
        return self.doctor.real_name if self.doctor else ""

    @property
    def doctor_department(self) -> str:
        return self.doctor.department if self.doctor else ""

    @property
    def doctor_title(self) -> str:
        return self.doctor.title if self.doctor else ""


class MedicalRecord(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "medical_record"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient.id"), nullable=False)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctor.id"), nullable=False)
    main_complaint: Mapped[str] = mapped_column(Text, nullable=False)
    diagnosis: Mapped[str] = mapped_column(Text, nullable=False)
    treatment_plan: Mapped[str] = mapped_column(Text, nullable=False)
    doctor_advice: Mapped[str] = mapped_column(Text, nullable=False)
    visit_date: Mapped[date] = mapped_column(Date, nullable=False)

    patient: Mapped["Patient"] = relationship(back_populates="medical_records")
    doctor: Mapped["Doctor"] = relationship(back_populates="medical_records")
    check_records: Mapped[list["CheckRecord"]] = relationship(back_populates="medical_record")
    bills: Mapped[list["Bill"]] = relationship(back_populates="medical_record")


class CheckRecord(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "check_record"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    medical_id: Mapped[int] = mapped_column(ForeignKey("medical_record.id"), nullable=False)
    check_item: Mapped[str] = mapped_column(String(100), nullable=False)
    result: Mapped[str] = mapped_column(Text, nullable=False)
    check_doctor: Mapped[str] = mapped_column(String(50), nullable=False)
    check_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    medical_record: Mapped["MedicalRecord"] = relationship(back_populates="check_records")


class Bill(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "bill"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient.id"), nullable=False)
    medical_id: Mapped[int] = mapped_column(ForeignKey("medical_record.id"), nullable=False)
    register_fee: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    check_fee: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    medicine_fee: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    treat_fee: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    total_money: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="未结算", nullable=False)
    pay_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    patient: Mapped["Patient"] = relationship(back_populates="bills")
    medical_record: Mapped["MedicalRecord"] = relationship(back_populates="bills")


class OperationLog(Base):
    __tablename__ = "operation_log"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("sys_user.id"), nullable=False)
    operate_type: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    operate_time: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )
    ip: Mapped[str] = mapped_column(String(50), nullable=False)
