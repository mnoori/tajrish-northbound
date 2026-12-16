#include "CedarPhysics.h"
int main(int argc,char** argv)
{
    return Cedar::RunTests(argc>1?argv[1]:"CedarBench.tsv")?0:1;
}
