import sqlalchemy as sa
import sqlalchemy.orm as orm
from sqlalchemy.orm import Session
import sqlalchemy.ext.declarative as dec
import logging

SqlAlchemyBase = dec.declarative_base()

__factory = None

logger = logging.getLogger(__name__)


def global_init(db_file):
    global __factory

    if __factory:
        logger.debug("База данных уже инициализирована")
        return

    if not db_file or not db_file.strip():
        error_msg = "Необходимо указать файл базы данных."
        logger.error(error_msg)
        raise Exception(error_msg)

    conn_str = f'sqlite:///{db_file.strip()}?check_same_thread=False'
    logger.info(f"Подключение к базе данных: {db_file}")

    try:
        engine = sa.create_engine(conn_str, echo=False)
        __factory = orm.sessionmaker(bind=engine)

        from . import __all_models

        SqlAlchemyBase.metadata.create_all(engine)
        logger.info("База данных успешно инициализирована, таблицы созданы")
    except RuntimeError:
        raise
    except Exception as e:
        logger.error(f"Ошибка при инициализации базы данных: {str(e)}", exc_info=True)
        raise


def create_session() -> Session:
    global __factory
    if __factory is None:
        logger.error("База данных не инициализирована. Вызовите global_init() сначала.")
        raise RuntimeError("База данных не инициализирована")
    return __factory()