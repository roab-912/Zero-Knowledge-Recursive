#include <stdio.h>
#include <iostream>
#include <assert.h>
#include "circom.hpp"
#include "calcwit.hpp"
void Chain_0_create(uint soffset,uint coffset,Circom_CalcWit* ctx,std::string componentName,uint componentFather);
void Chain_0_run(uint ctx_index,Circom_CalcWit* ctx);
Circom_TemplateFunction _functionTable[1] = { 
Chain_0_run };
Circom_TemplateFunction _functionTableParallel[1] = { 
NULL };
uint get_main_input_signal_start() {return 2;}

uint get_main_input_signal_no() {return 2;}

uint get_total_signal_no() {return 9805;}

uint get_number_of_components() {return 1;}

uint get_size_of_input_hashmap() {return 256;}

uint get_size_of_witness() {return 9603;}

uint get_size_of_constants() {return 4;}

uint get_size_of_io_map() {return 0;}

uint get_size_of_bus_field_map() {return 0;}

void release_memory_component(Circom_CalcWit* ctx, uint pos) {{

if (pos != 0){{

if(ctx->componentMemory[pos].subcomponents)
delete []ctx->componentMemory[pos].subcomponents;

if(ctx->componentMemory[pos].subcomponentsParallel)
delete []ctx->componentMemory[pos].subcomponentsParallel;

if(ctx->componentMemory[pos].outputIsSet)
delete []ctx->componentMemory[pos].outputIsSet;

if(ctx->componentMemory[pos].mutexes)
delete []ctx->componentMemory[pos].mutexes;

if(ctx->componentMemory[pos].cvs)
delete []ctx->componentMemory[pos].cvs;

if(ctx->componentMemory[pos].sbct)
delete []ctx->componentMemory[pos].sbct;

}}


}}


// function declarations
// template declarations
void Chain_0_create(uint soffset,uint coffset,Circom_CalcWit* ctx,std::string componentName,uint componentFather){
ctx->componentMemory[coffset].templateId = 0;
ctx->componentMemory[coffset].templateName = "Chain";
ctx->componentMemory[coffset].signalStart = soffset;
ctx->componentMemory[coffset].inputCounter = 2;
ctx->componentMemory[coffset].componentName = componentName;
ctx->componentMemory[coffset].idFather = componentFather;
ctx->componentMemory[coffset].subcomponents = new uint[0];
}

void Chain_0_run(uint ctx_index,Circom_CalcWit* ctx){
FrElement* circuitConstants = ctx->circuitConstants;
FrElement* signalValues = ctx->signalValues;
FrElement expaux[2];
FrElement lvar[4];
u64 mySignalStart = ctx->componentMemory[ctx_index].signalStart;
std::string myTemplateName = ctx->componentMemory[ctx_index].templateName;
std::string myComponentName = ctx->componentMemory[ctx_index].componentName;
u64 myFather = ctx->componentMemory[ctx_index].idFather;
u64 myId = ctx_index;
u32* mySubcomponents = ctx->componentMemory[ctx_index].subcomponents;
bool* mySubcomponentsParallel = ctx->componentMemory[ctx_index].subcomponentsParallel;
std::string* listOfTemplateMessages = ctx->listOfTemplateMessages;
uint sub_component_aux;
uint index_multiple_eq;
int cmp_index_ref_load = -1;
{
PFrElement aux_dest = &lvar[0];
// load src
// end load src
Fr_copy(aux_dest,&circuitConstants[0]);
}
{
PFrElement aux_dest = &lvar[1];
// load src
// end load src
Fr_copy(aux_dest,&circuitConstants[1]);
}
{
PFrElement aux_dest = &signalValues[mySignalStart + 3];
// load src
// end load src
Fr_copy(aux_dest,&signalValues[mySignalStart + 1]);
}
{
PFrElement aux_dest = &lvar[2];
// load src
// end load src
Fr_copy(aux_dest,&circuitConstants[2]);
}
Fr_lt(&expaux[0],&lvar[2],&circuitConstants[1]); // line circom 20
while(Fr_isTrue(&expaux[0])){
{
PFrElement aux_dest = &signalValues[mySignalStart + (((17 * Fr_toInt(&lvar[2])) + 0) + 8104)];
// load src
// end load src
Fr_copy(aux_dest,&signalValues[mySignalStart + ((1 * Fr_toInt(&lvar[2])) + 3)]);
}
{
PFrElement aux_dest = &lvar[3];
// load src
// end load src
Fr_copy(aux_dest,&circuitConstants[2]);
}
Fr_lt(&expaux[0],&lvar[3],&circuitConstants[0]); // line circom 22
while(Fr_isTrue(&expaux[0])){
{
PFrElement aux_dest = &signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 104)];
// load src
Fr_add(&expaux[0],&signalValues[mySignalStart + (((17 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 8104)],&signalValues[mySignalStart + 2]); // line circom 23
// end load src
Fr_copy(aux_dest,&expaux[0]);
}
{
PFrElement aux_dest = &signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 1704)];
// load src
Fr_mul(&expaux[0],&signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 104)],&signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 104)]); // line circom 24
// end load src
Fr_copy(aux_dest,&expaux[0]);
}
{
PFrElement aux_dest = &signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 3304)];
// load src
Fr_mul(&expaux[0],&signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 1704)],&signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 1704)]); // line circom 25
// end load src
Fr_copy(aux_dest,&expaux[0]);
}
{
PFrElement aux_dest = &signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 4904)];
// load src
Fr_mul(&expaux[0],&signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 3304)],&signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 1704)]); // line circom 26
// end load src
Fr_copy(aux_dest,&expaux[0]);
}
{
PFrElement aux_dest = &signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 6504)];
// load src
Fr_mul(&expaux[0],&signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 4904)],&signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 104)]); // line circom 27
// end load src
Fr_copy(aux_dest,&expaux[0]);
}
{
PFrElement aux_dest = &signalValues[mySignalStart + (((17 * Fr_toInt(&lvar[2])) + (1 * (Fr_toInt(&lvar[3]) + 1))) + 8104)];
// load src
Fr_add(&expaux[0],&signalValues[mySignalStart + (((16 * Fr_toInt(&lvar[2])) + (1 * Fr_toInt(&lvar[3]))) + 6504)],&signalValues[mySignalStart + 2]); // line circom 28
// end load src
Fr_copy(aux_dest,&expaux[0]);
}
{
PFrElement aux_dest = &lvar[3];
// load src
Fr_add(&expaux[0],&lvar[3],&circuitConstants[3]); // line circom 22
// end load src
Fr_copy(aux_dest,&expaux[0]);
}
Fr_lt(&expaux[0],&lvar[3],&circuitConstants[0]); // line circom 22
}
{
PFrElement aux_dest = &signalValues[mySignalStart + ((1 * (Fr_toInt(&lvar[2]) + 1)) + 3)];
// load src
// end load src
Fr_copy(aux_dest,&signalValues[mySignalStart + (((17 * Fr_toInt(&lvar[2])) + 16) + 8104)]);
}
{
PFrElement aux_dest = &lvar[2];
// load src
Fr_add(&expaux[0],&lvar[2],&circuitConstants[3]); // line circom 20
// end load src
Fr_copy(aux_dest,&expaux[0]);
}
Fr_lt(&expaux[0],&lvar[2],&circuitConstants[1]); // line circom 20
}
{
PFrElement aux_dest = &signalValues[mySignalStart + 0];
// load src
// end load src
Fr_copy(aux_dest,&signalValues[mySignalStart + 103]);
}
for (uint i = 0; i < 0; i++){
uint index_subc = ctx->componentMemory[ctx_index].subcomponents[i];
if (index_subc != 0){
assert(!(ctx->componentMemory[index_subc].inputCounter));
release_memory_component(ctx,index_subc);
}
}
}

void run(Circom_CalcWit* ctx){
Chain_0_create(1,0,ctx,"main",0);
Chain_0_run(0,ctx);
}

