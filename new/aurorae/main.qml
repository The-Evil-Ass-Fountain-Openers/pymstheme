/*
    SPDX-FileCopyrightText: 2012 Martin Gräßlin <mgraesslin@kde.org>

    SPDX-License-Identifier: GPL-2.0-or-later
*/
import QtQuick
import org.kde.kwin.decoration

Decoration {
    property bool leftText: true
    property int captionButtons: 15
    property int borderPx: 1

    // original button sizes - used for calculations against captionButtons
    property var closeSize: [0, 0]
    property var closeGlyphSizes: {}
    property var maxiSize: [0, 0]
    property var maxiGlyphSizes: {}
    property var restSize: [0, 0]
    property var restGlyphSizes: {}
    property var miniSize: [0, 0]
    property var miniGlyphSizes: {}
    property var helpSize: [0, 0]
    property var helpGlyphSizes: {}

    property var closeContent: [0, 0, 0, 0]
    property var maxiContent: [0, 0, 0, 0]
    property var restContent: [0, 0, 0, 0]
    property var miniContent: [0, 0, 0, 0]
    property var helpContent: [0, 0, 0, 0]

    property var topContent: [0, 0, 0, 0]
    property var topSizing: [28, 35, 9, 17]
    property var lefContent: [0, 0, 0, 0]
    property var lefSizing: [2, 1, 0, 0]
    property var rigContent: [0, 0, 0, 0]
    property var rigSizing: [1, 2, 0, 0]
    property var btmContent: [0, 0, 0, 0]
    property var btmSizing: [5, 5, 1, 2]

    // separate textures so that, if tall enough due to font, the originally intended size margins can be respected
    //  (height/width that == sizemargins + 1): texturehere, 0: croppedtexturehere
    property string topTexture: "top.png"
    property string lefTexture: "left.png"
    property string rigTexture: "right.png"
    property string btmTexture: "bottom.png"


	property int borderSize: decorationSettings.borderSize
    function readBorderSize() {
        switch (borderSize) {
        case DecorationOptions.BorderTiny:
            borders.setBorders(3);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderLarge:
            borders.setBorders(borderPx + 3);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderVeryLarge:
            borders.setBorders(borderPx + 4);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderHuge:
            borders.setBorders(borderPx + 5);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderVeryHuge:
            borders.setBorders(borderPx + 6);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderOversized:
            borders.setBorders(borderPx + 7);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderNormal: // fall through to default
        default:
            borders.setBorders(borderPx + 2);
            extendedBorders.setAllBorders(0);
            break;
        }
    }

	SystemPalette { id: palette; colorGroup: SystemPalette.Active }
    DecorationOptions {
        id: options
        deco: decoration
    }
    property var titleAlignment: leftText ? Text.AlignLeft : Text.AlignHCenter
    // set by readConfig after Component completed, ensures that buttons do not flicker
    property int animationDuration: 0
    property bool animateButtons: true
    id: root
    alpha: true
    Rectangle {
        color: "transparent"
        anchors {
            fill: parent
        }
        BorderImage {
            id: borderLeft
            anchors {
                left: parent.left
                top: top.bottom
                bottom: borderBottom.top
            }
            source: "left.png"
            border { left: root.lefSizing[0]; top: root.lefSizing[2]; right: root.lefSizing[1]; bottom: root.lefSizing[3] }
            horizontalTileMode: BorderImage.Stretch
            verticalTileMode: BorderImage.Stretch
            smooth: false
            visible: !decoration.client.maximized
            width: root.borders.left
        }
        BorderImage {
            id: borderRight
            anchors {
                right: parent.right
                top: top.bottom
                bottom: borderBottom.top
            }
            source: "right.png"
            border { left: root.rigSizing[0]; top: root.rigSizing[2]; right: root.rigSizing[1]; bottom: root.rigSizing[3] }
            horizontalTileMode: BorderImage.Stretch
            verticalTileMode: BorderImage.Stretch
            smooth: false
            visible: !decoration.client.maximized
            width: root.borders.right
        }
        BorderImage {
            id: borderBottom
            anchors {
                left: parent.left
                right: parent.right
                bottom: parent.bottom
            }
            source: "bottom.png"
            border { left: root.btmSizing[0]; top: root.btmSizing[2]; right: root.btmSizing[1]; bottom: root.btmSizing[3] }
            horizontalTileMode: BorderImage.Stretch
            verticalTileMode: BorderImage.Stretch
            smooth: false
            height: root.borders.bottom
            visible: !decoration.client.maximized
        }

        Rectangle {
            id: top
            property real normalHeight: titleRow.normalHeight + 1
            property real maximizedHeight: titleRow.maximizedHeight + 1
            height: decoration.client.maximized ? maximizedHeight : normalHeight
            anchors {
                left: parent.left
                right: parent.right
                top: parent.top
            }
            BorderImage {
                anchors.fill: parent
                source: "top.png"
                border { left: root.btmSizing[0]; top: root.btmSizing[2]; right: root.btmSizing[1]; bottom: root.btmSizing[3] }
                horizontalTileMode: BorderImage.Stretch
                verticalTileMode: BorderImage.Stretch
                smooth: false
            }

            Item {
                id: titleRow
                property real captionHeight: caption.implicitHeight + 4
                property int topMargin: 3
                property int bottomMargin: 1
                property real normalHeight: captionHeight + bottomMargin + topMargin
                property real maximizedHeight: captionHeight + bottomMargin
                anchors {
                    left: parent.left
                    right: parent.right
                    top: parent.top
                    topMargin: decoration.client.maximized ? 0 : titleRow.topMargin
                    leftMargin: decoration.client.maximized ? 0 : 3
                    rightMargin: decoration.client.maximized ? 0 : 3
                    bottomMargin: titleRow.bottomMargin
                }
                ButtonGroup {
                    id: leftButtonGroup
                    spacing: 1
                    explicitSpacer: root.captionButtons
                    menuButton: menuButtonComponent
                    appMenuButton: appMenuButtonComponent
                    minimizeButton: minimizeButtonComponent
                    maximizeButton: maximizeButtonComponent
                    keepBelowButton: keepBelowButtonComponent
                    keepAboveButton: keepAboveButtonComponent
                    helpButton: helpButtonComponent
                    shadeButton: shadeButtonComponent
                    allDesktopsButton: stickyButtonComponent
                    closeButton: closeButtonComponent
                    buttons: options.titleButtonsLeft
                    anchors {
                        top: parent.top
                        left: parent.left
                    }
                }
                Text {
                    id: caption
                    textFormat: Text.PlainText
                    anchors {
                        top: parent.top
                        left: leftButtonGroup.right
                        right: rightButtonGroup.left
                        rightMargin: 5
                        leftMargin: 5
                        topMargin: 3
                    }
                    color: options.fontColor
                    Behavior on color {
                        ColorAnimation { duration: root.animationDuration }
                    }
                    text: decoration.client.caption
                    font: options.titleFont
                    elide: Text.ElideMiddle
                    renderType: Text.NativeRendering
                    horizontalAlignment: root.titleAlignment
                }
                ButtonGroup {
                    id: rightButtonGroup
                    spacing: 1
                    explicitSpacer: root.captionButtons
                    menuButton: menuButtonComponent
                    appMenuButton: appMenuButtonComponent
                    minimizeButton: minimizeButtonComponent
                    maximizeButton: maximizeButtonComponent
                    keepBelowButton: keepBelowButtonComponent
                    keepAboveButton: keepAboveButtonComponent
                    helpButton: helpButtonComponent
                    shadeButton: shadeButtonComponent
                    allDesktopsButton: stickyButtonComponent
                    closeButton: closeButtonComponent
                    buttons: options.titleButtonsRight
                    anchors {
                        top: parent.top
                        right: parent.right
                    }
                }
                Component.onCompleted: {
                    decoration.installTitleItem(titleRow);
                }
            }
        }

        Item {
            id: innerBorder
            anchors.fill: parent

            Rectangle {
                anchors {
                    fill: parent
                    leftMargin: root.borders.left
                    rightMargin: root.borders.right
                    topMargin: root.borders.top
                    bottomMargin: root.borders.bottom
                }
                color: root.palette.window
            }
        }
    }

    Component {
        id: maximizeButtonComponent
        TButton {
            objectName: "maximizeButton"
            buttonType: DecorationOptions.DecorationButtonMaximizeRestore
            size: root.captionButtons
        }
    }
    Component {
        id: keepBelowButtonComponent
        TButton {
            buttonType: DecorationOptions.DecorationButtonKeepBelow
            size: root.captionButtons
        }
    }
    Component {
        id: keepAboveButtonComponent
        TButton {
            buttonType: DecorationOptions.DecorationButtonKeepAbove
            size: root.captionButtons
        }
    }
    Component {
        id: helpButtonComponent
        TButton {
            buttonType: DecorationOptions.DecorationButtonQuickHelp
            size: root.captionButtons
        }
    }
    Component {
        id: minimizeButtonComponent
        TButton {
            buttonType: DecorationOptions.DecorationButtonMinimize
            size: root.captionButtons
        }
    }
    Component {
        id: shadeButtonComponent
        TButton {
            buttonType: DecorationOptions.DecorationButtonShade
            size: root.captionButtons
        }
    }
    Component {
        id: stickyButtonComponent
        TButton {
            buttonType: DecorationOptions.DecorationButtonOnAllDesktops
            size: root.captionButtons
        }
    }
    Component {
        id: closeButtonComponent
        TButton {
            buttonType: DecorationOptions.DecorationButtonClose
            size: root.captionButtons
        }
    }
    Component {
        id: menuButtonComponent
        MenuButton {
            width: 16 //FIXME
            height: 16
        }
    }
    Component {
        id: appMenuButtonComponent
        TButton {
            buttonType: DecorationOptions.DecorationButtonApplicationMenu
            size: root.captionButtons
        }
    }
    Component.onCompleted: {
        borders.setBorders(3);
        borders.setTitle(top.normalHeight);
        maximizedBorders.setTitle(top.maximizedHeight);
        root.readBorderSize();
    }
    Connections {
        target: decorationSettings
        function onBorderSizeChanged() {
            root.readBorderSize();
        }
    }
}
