#include <iostream>
#include <vector>

#include "colour.h"
#include "canvas.h"
#include "pixel_selector.h"

using namespace std;

vector<Colour> palette;

void displayPalette() {
    cout << "\n====== COLOUR PALETTE ======\n";

    for (const Colour& c : palette) {
        cout << "ID: " << c.id
             << " | RGB: (" << c.red << ", "
             << c.green << ", " << c.blue << ")\n";
    }

    cout << "============================\n";
}

int main() {
    int rows, cols;

    cout << "===== PIXEL ART EDITOR =====\n";
    cout << "Create your own pixel canvas!\n\n";

    cout << "Enter canvas height (rows): ";
    if (!(cin >> rows) || rows <= 0) {
        cout << "Invalid number of rows.\n";
        return 1;
    }

    cout << "Enter canvas width (columns): ";
    if (!(cin >> cols) || cols <= 0) {
        cout << "Invalid number of columns.\n";
        return 1;
    }

    Canvas myCanvas(rows, cols, 0);

    palette.push_back({1, 255, 0, 0});
    palette.push_back({2, 0, 255, 0});
    palette.push_back({3, 0, 0, 255});

    int selectedColour = 1;
    PixelSelector selector(selectedColour);
    int choice;

    myCanvas.displayCanvas();

    do {
        cout << "\n========== EDITOR MENU ==========\n";
        cout << "1. Draw a pixel\n";
        cout << "2. Erase a pixel\n";
        cout << "3. Fill connected area (BFS)\n";
        cout << "4. Undo last action\n";
        cout << "5. Redo last action\n";
        cout << "6. Clear canvas\n";
        cout << "7. View canvas\n";
        cout << "8. Exit editor\n";
        cout << "9. Add custom RGB colour\n";
        cout << "10. Select colour\n";
        cout << "11. Display colour palette\n";
        cout << "=================================\n";
        cout << "Choose a tool (1-11): ";

        if (!(cin >> choice)) {
            cout << "Invalid input. Please enter a number.\n";
            return 1;
        }

        int row, col;

        switch (choice) {
        case 1: {
            cout << "Enter row and column: ";
            cin >> row >> col;

            if (selector.selectPixel(row, col, rows, cols)) {
                selector.changeColor(myCanvas);
            }

            myCanvas.displayCanvas();
            break;
        }

        case 2:
            cout << "Enter row and column to erase: ";
            cin >> row >> col;

            myCanvas.erasePixel(row, col);
            myCanvas.displayCanvas();
            break;

        case 3:
            cout << "Enter starting row and column: ";
            cin >> row >> col;

            myCanvas.floodFill(row, col, selectedColour);
            myCanvas.displayCanvas();
            break;

        case 4:
            myCanvas.undo();
            myCanvas.displayCanvas();
            break;

        case 5:
            myCanvas.redo();
            myCanvas.displayCanvas();
            break;

        case 6:
            myCanvas.clearCanvas();
            myCanvas.displayCanvas();
            break;

        case 7:
            myCanvas.displayCanvas();
            break;

        case 8:
            cout << "Thanks for using Pixel Art Editor!\n";
            break;

        case 9: {
            int r, g, b;

            cout << "Enter RGB values (0-255): ";
            if (!(cin >> r >> g >> b)) {
                cout << "Invalid input.\n";
                return 1;
            }

            if (r < 0 || r > 255 ||
                g < 0 || g > 255 ||
                b < 0 || b > 255) {
                cout << "RGB values must be between 0 and 255.\n";
                break;
            }

            int newID = 1;
            for (const Colour& c : palette) {
                if (c.id >= newID) {
                    newID = c.id + 1;
                }
            }

            palette.push_back({newID, r, g, b});
            cout << "Custom colour added successfully!\n";
            cout << "Your new colour ID is: " << newID << '\n';
            break;
        }

        case 10: {
            displayPalette();

            int id;
            cout << "Enter the colour ID to select: ";
            if (!(cin >> id)) {
                cout << "Invalid input.\n";
                return 1;
            }

            bool found = false;
            for (const Colour& c : palette) {
                if (c.id == id) {
                    selectedColour = id;
                    selector.selectColour(id, palette);
                    found = true;
                    break;
                }
            }

            if (!found) {
                cout << "Invalid colour ID.\n";
            }

            break;
        }

        case 11:
            displayPalette();
            break;

        default:
            cout << "Invalid choice. Please choose 1-11.\n";
            break;
        }

    } while (choice != 8);

    return 0;
}