#include <mpi.h>
#include <stdlib.h>
#include <time.h>

int main(int argc, char** argv)
{
    MPI_Init(&argc, &argv);

    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    int n = 100;
    double a[100];

    srand(time(NULL) + rank);

    for (int i = 0; i < n; i++)
        a[i] = (double)(rand() % 10 + 1);

    double local = 1.0;
    for (int i = 0; i < n; i++)
        local *= a[i];

    double global;

    if (rank == 0)
    {
        global = local;

        for (int i = 1; i < size; i++)
        {
            double tmp;
            MPI_Recv(&tmp, 1, MPI_DOUBLE, i, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
            global *= tmp;
        }

        for (int i = 1; i < size; i++)
            MPI_Send(&global, 1, MPI_DOUBLE, i, 1, MPI_COMM_WORLD);
    }
    else
    {
        MPI_Send(&local, 1, MPI_DOUBLE, 0, 0, MPI_COMM_WORLD);
        MPI_Recv(&global, 1, MPI_DOUBLE, 0, 1, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
    }

    MPI_Finalize();
    return 0;
}