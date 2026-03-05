from sqlalchemy import Column, Integer, String, Date, TIMESTAMP, Text, text
from sqlalchemy.orm import declarative_base

Base = declarative_base() #every model inherits from base

class SpecMaster(Base): #class inherits from base - maps to db table
    __tablename__ = 'spec_master'

    id = Column(Integer, primary_key=True, autoincrement=True) #primary key, INT, auto-increment
    sku = Column(String(50), nullable=False) #VARCAR(50), not null
    principal_code = Column(String(50), nullable=False)
    component_type = Column(Integer, nullable=False)
    spec_code = Column(String(100), nullable=False) #VARCHAR(100), not null
    implementation_date = Column(Date) #DATE, can be null
    created_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP')) #TIMESTAMP MySQL

class BatchLog(Base):
    __tablename__ = 'batch_log'

    id = Column(Integer, primary_key=True, autoincrement=True)
    log_timestamp = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))
    checker_name = Column(String(100))
    principal_code = Column(String(50))
    sku = Column(String(50))
    batch_number = Column(String(50))
    carton_code = Column(String(100))
    pi_code = Column(String(100))
    label_code = Column(String(100))
    blister_code = Column(String(100))
    sticker_code = Column(String(100))
    other1_code = Column(String(100))
    other2_code = Column(String(100))
    other3_code = Column(String(100))
    follow_up_actions = Column(Text, nullable=True)

class SpecDocLog(Base):
    __tablename__ = 'specdoc_log'

    id = Column(Integer, primary_key=True, autoincrement=True)
    log_timestamp = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))
    checker_name = Column(String(100))
    principal_code = Column(String(50))
    sku = Column(String(50))
    batch_number = Column(String(50))
    spec_doc_id = Column(String(100))
    carton_code = Column(String(100))
    pi_code = Column(String(100))
    label_code = Column(String(100))
    blister_code = Column(String(100))
    sticker_code = Column(String(100))
    other1_code = Column(String(100))
    other2_code = Column(String(100))
    other3_code = Column(String(100))
    follow_up_actions = Column(Text, nullable=True)

class AgencyMapping(Base):
    __tablename__ = 'agency_mapping'

    id = Column(Integer, primary_key=True, autoincrement=True)
    principal_code = Column(String(50), unique=True, nullable=False)
    principal_name = Column(String(255), nullable=False)
    agency_name = Column(String(255))

class ItemMaster(Base):
    __tablename__ = 'item_master'

    sku = Column(String(50), primary_key=True, nullable=False)
    description = Column(String(255), nullable=False)