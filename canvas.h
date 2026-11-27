#ifndef CANVAS_H
#define CANVAS_H

#include <iostream>
#include <vector>
#include <stack>
#include <queue>
#include <utility>

#include "colour.h"

using namespace std;

class PixelChange {
public:
    int row;
    int cols;
    int oldColour;
    int newColour;
};

class Action {
public:
    vector<PixelChange> changes;
};

class Canvas {
private:
    int rows;
    int cols;
    int backgroundColor;

    vector<vector<int>> grid;

    stack<Action> undoStack;
    stack<Action> redoStack;

    bool isValid(int r, int c) const {
        return r >= 0 && r < rows &&
               c >= 0 && c < cols;
    }

    void clearRedoStack() {
        while (!redoStack.empty()) {
            redoStack.pop();
        }
    }

    void recordPixelChange(Action& action,
                           int r, int c,
                           int oldColour, int newColour) {
        PixelChange change;
        change.row = r;
        change.cols = c;
        change.oldColour = oldColour;
        change.newColour = newColour;

        action.changes.push_back(change);
    }

public:
    Canvas(int r = 16, int c = 16, int bg = 0) {
        rows = r;
        cols = c;
        backgroundColor = bg;

        grid = vector<vector<int>>(
            rows, vector<int>(cols, backgroundColor)
        );
    }

    int getPixel(int r, int c) const {
        if (!isValid(r, c)) {
            return -1;
        }

        return grid[r][c];
    }

    void drawPixel(int r, int c, int colour) {
        if (!isValid(r, c)) {
            cout << "Invalid position!\n";
            return;
        }

        int oldColour = grid[r][c];

        if (oldColour == colour) {
            cout << "Pixel already has this colour.\n";
            return;
        }

        Action action;
        recordPixelChange(action, r, c, oldColour, colour);

        grid[r][c] = colour;

        undoStack.push(action);
        clearRedoStack();
    }

    void erasePixel(int r, int c) {
        drawPixel(r, c, backgroundColor);
    }

    void undo() {
        if (undoStack.empty()) {
            cout << "Nothing to undo.\n";
            return;
        }

        Action action = undoStack.top();
        undoStack.pop();

        for (const PixelChange& change : action.changes) {
            grid[change.row][change.cols] = change.oldColour;
        }

        redoStack.push(action);
        cout << "Undo successful.\n";
    }

    void redo() {
        if (redoStack.empty()) {
            cout << "Nothing to redo.\n";
            return;
        }

        Action action = redoStack.top();
        redoStack.pop();

        for (const PixelChange& change : action.changes) {
            grid[change.row][change.cols] = change.newColour;
        }

        undoStack.push(action);
        cout << "Redo successful.\n";
    }

    void floodFill(int startRow, int startCol, int newColour) {
        if (!isValid(startRow, startCol)) {
            cout << "Invalid position!\n";
            return;
        }

        int oldColour = grid[startRow][startCol];

        if (oldColour == newColour) {
            cout << "Area already has this colour.\n";
            return;
        }

        Action action;
        queue<pair<int, int>> q;

        grid[startRow][startCol] = newColour;
        recordPixelChange(action, startRow, startCol, oldColour, newColour);

        q.push({startRow, startCol});

        int dr[] = {-1, 1, 0, 0};
        int dc[] = {0, 0, -1, 1};

        while (!q.empty()) {
            pair<int, int> current = q.front();
            q.pop();

            int row = current.first;
            int col = current.second;

            for (int i = 0; i < 4; i++) {
                int nr = row + dr[i];
                int nc = col + dc[i];

                if (isValid(nr, nc) && grid[nr][nc] == oldColour) {
                    grid[nr][nc] = newColour;
                    recordPixelChange(action, nr, nc, oldColour, newColour);
                    q.push({nr, nc});
                }
            }
        }

        undoStack.push(action);
        clearRedoStack();

        cout << "Flood Fill successful.\n";
    }

    void clearCanvas() {
        Action action;

        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                int oldColour = grid[r][c];

                if (oldColour != backgroundColor) {
                    recordPixelChange(action, r, c, oldColour, backgroundColor);
                    grid[r][c] = backgroundColor;
                }
            }
        }

        if (!action.changes.empty()) {
            undoStack.push(action);
            clearRedoStack();
            cout << "Canvas cleared.\n";
        } else {
            cout << "Canvas is already empty.\n";
        }
    }

    void displayCanvas() const {
        cout << "\n=== CANVAS (" << rows << " x " << cols << ") ===\n";

        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] == backgroundColor) {
                    cout << ". ";
                } else if (grid[r][c] == 1) {
                    cout << "# ";
                } else {
                    cout << grid[r][c] << " ";
                }
            }
            cout << '\n';
        }

        cout << "===================\n";
    }
};

#endif