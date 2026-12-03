cmake_minimum_required(VERSION 4.1.0-rc1)
project(Parallel_Life LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)


find_package(OpenMP REQUIRED)

add_library(Raylib STATIC IMPORTED)

set_target_properties(Raylib PROPERTIES
    IMPORTED_LOCATION "${CMAKE_CURRENT_SOURCE_DIR}/lib/libraylib.a"
    INTERFACE_INCLUDE_DIRECTORIES "${CMAKE_CURRENT_SOURCE_DIR}/lib"
)

if(WIN32)
    target_link_libraries(Raylib INTERFACE
    winmm gdi32 opengl32)
endif()


add_library(Life STATIC)
target_sources(Life 
    PRIVATE
      src/Life.cpp
      src/LifeSeq.cpp
      src/LifeOMPRows.cpp
      src/LifeOMPColumns.cpp
      src/LifeOMPBlocks.cpp
      src/LifeThreads.cpp

    PUBLIC
      FILE_SET HEADERS 
      BASE_DIRS
        include 
      FILES 
        include/Life.hpp
        include/LifeSeq.hpp
        include/LifeOMPRows.hpp
        include/LifeOMPColumns.hpp
        include/LifeOMPBlocks.hpp
        include/LifeThreads.hpp
)

target_include_directories(Life PUBLIC include) # Check if necessary
target_link_libraries(Life PUBLIC OpenMP::OpenMP_CXX) # Check


add_library(App STATIC)
target_sources(App
    PRIVATE
      src/App.cpp
      src/AppState.cpp
      src/AppUI.cpp
      src/raygui_impl.cpp

    PUBLIC
      FILE_SET HEADERS 
      BASE_DIRS
        include 
      FILES 
        include/App.hpp
        include/AppState.hpp
        include/AppUI.hpp
)
target_include_directories(App PUBLIC 
    include 
    lib
)


target_link_libraries(App PUBLIC Life Raylib)

add_executable(GoL)
target_sources(GoL
    PRIVATE
    src/main.cpp
)

target_link_libraries(GoL PRIVATE App)

add_executable(benchmarking console/benchmarking.cpp)
target_link_libraries(benchmarking PRIVATE Life)
target_include_directories(benchmarking PRIVATE
    include
)
add_executable(test console/test.cpp)
target_link_libraries(test PRIVATE Life)
target_include_directories(test PRIVATE
    include
)
