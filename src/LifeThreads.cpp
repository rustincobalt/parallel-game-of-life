#include "LifeThreads.hpp"


#include <iostream>

void LifeThreads::configureThreads(){

    running = true;
    totalWorkers = 0;
    finishedWorkers = 0;
    currentFrame = 0;

    const int realRows = rows - 2;
    const int baseRows = realRows / threadsNumber;
    const int remainder = realRows % threadsNumber;
    int currentRow = 1;

    workRanges.resize(threadsNumber);

    totalWorkers = 0;
    for (int i = 0; i < threadsNumber && currentRow < rows-1; i++) {
        int rowsForThread = baseRows + (i < remainder);
        workRanges[i].stRow = currentRow;
        workRanges[i].enRow = currentRow + rowsForThread - 1;
        currentRow = workRanges[i].enRow + 1;
        totalWorkers++;
    }
    
    std::cout << totalWorkers << "\n";
    threads.reserve(totalWorkers);

    for (int i = 0; i < totalWorkers; i++) {
        threads.emplace_back(&LifeThreads::workerFunction, this, i);
    }
}


void LifeThreads::loadPrimitive(int primitiveId){
    Life::loadPrimitive(primitiveId);
    configureThreads();
}


LifeThreads::LifeThreads(int h, int w, int threadsNumber):
    Life(h, w),
    threadsNumber(threadsNumber)
{
    configureThreads();
}

LifeThreads::LifeThreads(int h, int w, uint32_t deadColor, uint32_t aliveColor, int threadsNumber):
    Life(h, w, deadColor, aliveColor),
    threadsNumber(threadsNumber)
{
    configureThreads();
}

LifeThreads::~LifeThreads() {
    // 1. Signal shutdown under the lock
    {
        std::lock_guard<std::mutex> locker(syncMutex);
        running = false;
    }
    
    // 2. Wake up all workers so they can evaluate the "!running" condition
    condWorkersCanStart.notify_all();
    condWorkersFinished.notify_all(); // Just in case the main thread or a worker is stuck at the end gate

    // 3. Join all worker threads to ensure clean exit before member variables are destroyed
    for (thread& worker : threads) {
        if (worker.joinable()) {
            worker.join();
        }
    }
}


void LifeThreads::workerFunction(int threadId){

    ThreadWork work = workRanges[threadId];
    int nextFrameToProcess = 1;


    while(running){
        {
            std::unique_lock<std::mutex> locker(syncMutex);
            condWorkersCanStart.wait(locker, [this, nextFrameToProcess]() -> bool {
                return currentFrame >= nextFrameToProcess || !running;
            });
            
            if (!running) return;
        }

        updateBlock(currGrid, nextGrid, work.stRow, work.enRow, 1, width - 2);

        // 3. Report to Gate 2: Track completion
        {
            std::lock_guard<mutex> locker(syncMutex);
            finishedWorkers++;
            
            if (finishedWorkers == totalWorkers) {
                // The absolute last worker wakes up the main thread in updateGrid()
                condWorkersFinished.notify_one(); 
            }
        }


        nextFrameToProcess++;
    }

    return;
}


void LifeThreads::updateGrid()
{

    updateHorizontalPadding(currGrid, 1, rows - 2);
    updateVerticalPadding(currGrid, 1, width - 2);
    updateCornersPadding(currGrid);

    {
        std::lock_guard<mutex> locker(syncMutex);
        finishedWorkers = 0;
        currentFrame++;
    }
    condWorkersCanStart.notify_all();

    std::unique_lock<mutex> locker(syncMutex);
    condWorkersFinished.wait(locker, [this]() -> bool {
        return finishedWorkers == totalWorkers;
    });
    
    currGrid.swap(nextGrid);
}

void LifeThreads::calcPixels(){
    calcPixelsRowRange(currGrid, 1, rows-2);
}

void LifeThreads::runUpdateIterations(int iterations){
    for (int i = 0; i < iterations; i++)
        this->updateGrid();
}