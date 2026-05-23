#include <iostream>
using namespace std;

#include "constant.h"
#include "formula.h"
#include "Param.h"
#include "MemCell.h"
#include "SubArray.h"
#include "Technology.h"

int main(){
    
    Param inputParam;
    Technology tech;
    tech.Initialize(inputParam);
    MemCell memcell;
    memcell.Initialize(inputParam);
    SubArray subarray(inputParam, tech, memcell);
    subarray.Initialize(128,128);
    subarray.CalculateArea();
    subarray.CalculateLatency();
    subarray.CalculatePower();
    subarray.PrintProperty();
    
    return 0;
}


