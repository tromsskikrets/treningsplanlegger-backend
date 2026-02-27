# Building the project
This repo contains a docker file which might be built and run to start the server.
If building this standalone, the following environment variables need to be set:
```
    # Database
    DB_HOST=db
    DB_EXPOSED_PORT=5432
    DB_INTERNAL_PORT=5432
    DB_PASSWORD='Treningsplanlegger2024'

    # Backend
    BACKEND_CORS_ORIGIN='["localhost:5173"]'
    BACKEND_HOST=backend
    BACKEND_EXPOSED_PORT=8080
    BACKEND_INTERNAL_PORT=80
    BACKEND_DEV=True

    #OIDC IDP
    OIDC_ISSUER=
    OIDC_CLIENT_ID=
    OIDC_REDIRECT_URL=
    JWKS_URL=
```

In the [treningsplanlegger](https://gitlab.sintef.no/treningsplanlegger) group there is another repository called [deployment](https://gitlab.sintef.no/treningsplanlegger/deployment). This repo contains docker-compose files that can be used to build the project with a accompanying postgres database.

# Running migrations
The project uses [Alembic](https://alembic.sqlalchemy.org/en/latest/) for migrations. 

To update the database to the newest state run;

``` alembic upgrade head ```

> If it is the first time you're running this command it might be beneficial to have a empty database.

## Adding database updates
If you are applying changes to the database you will need to create a new migration revision. There are two ways to do this.

### Automatically generate new revision
Alembic can check the [models.py](./models.py) file and compare it against the database and automatically figure out the database changes needed to update the database.

To do this run the following command:

``` alembic revision --autogenerate -m "[MIGRATION MESSAGE]" ```

Remember to change __MIGRATION MESSAGE__ to a message describing the changes you have done. Similar to a git commit message.

> Alembic autogenerate is not perfect, there are some changes it won't be able to detect. Therefore it is allways good practice to check the revision file created in ```./alembic/version``` to see that it reflects the changes you want to do. For more information about the shortcomings of Alembic autogenerate check the [documentation](https://alembic.sqlalchemy.org/en/latest/autogenerate.html)

### Manually generate new revision
> __OBS!__: You should really know what you are doing if you want to manually create migrations. Most of the time alembics _autogenerate_ should do the trick

If you know you are making changes that autogenerate won't recognize, you will have to create the migrations manually.

To do this run the following command:
```  alembic revision -m "[MIGRATION MESSAGE]" ```

This will create a file in ```./alembic/version``` that looks like this:
You can now fill in the ```upgrade()``` and ```downgrade()``` methods to reflect the changes you want to be able to do to the database. 

```upgrade()``` Should include the changes needed to update the current status of the database to your new state.

```downgrade()``` Should include the changes needed to downgrade your new database state to the current state.

Check [Alembics documentation](https://alembic.sqlalchemy.org/en/latest/tutorial.html) for information about the methods you can use within ```upgrade()``` and ```downgrade()```.

```
"""[MIGRATION MESSAGE]

Revision ID: 81aaf984bc80
Revises: b79fcc16e6b6
Create Date: 2024-06-26 10:47:05.248216

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '81aaf984bc80'
down_revision: Union[str, None] = 'b79fcc16e6b6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
```