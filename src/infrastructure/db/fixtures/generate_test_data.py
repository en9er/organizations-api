import argparse

from sqlalchemy import delete

from src.infrastructure.db.models import (
    ActivityModel,
    BuildingModel,
    OrganizationModel,
    organization_activity,
)
from src.infrastructure.db.session import _async_session

BUILDINGS = [
    dict(
        address='г. Москва, Красная площадь 3', latitude=55.754868, longitude=37.62131
    ),
    dict(
        address='г. Новосибирск, ул. Блюхера 32/1',
        latitude=54.990013,
        longitude=82.901646,
    ),
]

ACTIVITIES = [
    dict(name='Еда', parent=None),
    dict(name='Мясная продукция', parent='Еда'),
    dict(name='Молочная продукция', parent='Еда'),
    dict(name='Автомобили', parent=None),
    dict(name='Грузовые', parent='Автомобили'),
    dict(name='Легковые', parent='Автомобили'),
    dict(name='Запчасти', parent='Легковые'),
    dict(name='Аксессуары', parent='Легковые'),
]


ORGANIZATIONS = [
    dict(
        name='ООО «Рога и Копыта»',
        phone_numbers=['2-222-222', '3-333-333'],
        building_address='г. Москва, Красная площадь 3',
        activity_names=['Молочная продукция'],
    ),
    dict(
        name='ООО «Мясной рай»',
        phone_numbers=['8-923-666-13-13'],
        building_address='г. Новосибирск, ул. Блюхера 32/1',
        activity_names=['Мясная продукция'],
    ),
    dict(
        name='АвтоМир',
        phone_numbers=['8-800-555-35-35'],
        building_address='г. Москва, Красная площадь 3',
        activity_names=['Легковые', 'Аксессуары'],
    ),
]


async def main(action: str):
    """Генерация тестовых данных для каталога организаций"""
    async with _async_session() as session:
        async with session.begin():
            if action == 'generate':
                # здания
                building_objs = {}
                for b in BUILDINGS:
                    obj = BuildingModel(
                        address=b['address'],
                        latitude=b['latitude'],
                        longitude=b['longitude'],
                    )
                    session.add(obj)
                    await session.flush()  # чтобы получить id
                    building_objs[b['address']] = obj

                # дерево деятельностей
                activity_objs = {}
                # корневые
                for a in ACTIVITIES:
                    if a['parent'] is None:
                        obj = ActivityModel(name=a['name'], parent_id=None)
                        session.add(obj)
                        await session.flush()
                        activity_objs[a['name']] = obj
                # дочерние
                for a in ACTIVITIES:
                    if a['parent'] is not None:
                        parent_obj = activity_objs[a['parent']]
                        obj = ActivityModel(name=a['name'], parent_id=parent_obj.id)
                        session.add(obj)
                        await session.flush()
                        activity_objs[a['name']] = obj

                # организации
                for org in ORGANIZATIONS:
                    building = building_objs[org['building_address']]
                    activities = [activity_objs[name] for name in org['activity_names']]
                    org_model = OrganizationModel(
                        name=org['name'],
                        phone_numbers=','.join(org['phone_numbers']),
                        building_id=building.id,
                    )
                    session.add(org_model)
                    await session.flush()
                    # связи с деятельностями
                    for act in activities:
                        await session.execute(
                            organization_activity.insert().values(
                                organization_id=org_model.id, activity_id=act.id
                            )
                        )
                print('Тестовые данные успешно сгенерированы!')

            if action == 'clear':
                await session.execute(delete(organization_activity))
                await session.execute(delete(OrganizationModel))
                await session.execute(delete(ActivityModel))
                await session.execute(delete(BuildingModel))

        await session.commit()


if __name__ == '__main__':
    import asyncio

    parser = argparse.ArgumentParser(description='Работа с тестовыми данными в бд.')
    parser.add_argument(
        'action',
        choices=['generate', 'clear'],
        help='Действие: добавление, удаление данных.',
    )
    parser.add_argument(
        '--num', type=int, default=5, help='Количество тикетов для генерации.'
    )
    args = parser.parse_args()
    asyncio.run(main(args.action))
