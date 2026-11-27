#ifndef PIXEL_SELECTOR_H
#define PIXEL_SELECTOR_H

#include <iostream>
#include <vector>

#include "colour.h"
#include "canvas.h"

class PixelSelector {
private:
    int selectedRow;
    int selectedCol;
    int selectedColour;
    bool hasSelection;

public:
    explicit PixelSelector(int defaultColour = 1)
        : selectedRow(-1),
          selectedCol(-1),
          selectedColour(defaultColour),
          hasSelection(false) {}

    bool isValidPixel(int r, int c, int rows, int cols) const {
        return r >= 0 && r < rows &&
               c >= 0 && c < cols;
    }

    bool selectPixel(int r, int c, int rows, int cols) {
        if (!isValidPixel(r, c, rows, cols)) {
            std::cout << "Invalid pixel position!\n";
            hasSelection = false;
            return false;
        }

        selectedRow = r;
        selectedCol = c;
        hasSelection = true;

        std::cout << "Pixel (" << r << ", " << c << ") selected.\n";
        return true;
    }

    bool changeColor(Canvas& canvas) {
        if (!hasSelection) {
            std::cout << "No pixel selected. Select a pixel first.\n";
            return false;
        }

        canvas.drawPixel(selectedRow, selectedCol, selectedColour);
        return true;
    }

    bool selectColour(int id, const std::vector<Colour>& palette) {
        for (const Colour& c : palette) {
            if (c.id == id) {
                selectedColour = id;
                std::cout << "Colour " << id << " selected.\n";
                return true;
            }
        }

        std::cout << "Invalid colour ID.\n";
        return false;
    }

    bool hasPixelSelected() const { return hasSelection; }
    int getRow() const { return selectedRow; }
    int getCol() const { return selectedCol; }
    int getSelectedColour() const { return selectedColour; }

    void clearSelection() {
        hasSelection = false;
        selectedRow = -1;
        selectedCol = -1;
    }
};

#endif