#pragma once

#include <thread>
#include <mutex>
#include <condition_variable>

#include "Life.hpp"

using std::thread;
using std::mutex;


class LifeThreads : public Life {

private:

    struct ThreadWork {
        int stRow;
        int enRow;
    };

    int threadsNumber;
    
    vector<std::thread> threads;
    vector<ThreadWork> workRanges;

    bool running;
    std::mutex syncMutex;
    std::condition_variable condWorkersCanStart;
    std::condition_variable condWorkersFinished;

    int totalWorkers;
    int finishedWorkers;
    int currentFrame;

    void configureThreads();
    void workerFunction(int threadId);
public:

    LifeThreads(int h, int w, int threadsNumber);

    LifeThreads(int h, int w, uint32_t deadColor, uint32_t aliveColor, int threadsNumber);

    ~LifeThreads();

    virtual void updateGrid() override;
    virtual void runUpdateIterations(int iterations) override;
    virtual void calcPixels() override;

    virtual void loadPrimitive(int) override;
};