# SimulIDE for ALT p11, stable branch 1.1.0 with the latest upstream fixes.
#
# Based on the ALT package simulide 1.1.0-alt1.rev1917 (Anton Midyukov).
# Reason for this package: p11 ships 1.0.0 (2023). Sisyphus ships a snapshot
# of the development branch (1.2.0, August 2025, later renamed to 2.x), while
# upstream recommends 1.1.0 as the stable version: SR2 was released in March
# 2026 and the stable branch got more fixes in April 2026.
#
# Differences from the ALT package:
#  - the source is the upstream git tree of the stable branch, not a snapshot
#    of the development branch;
#  - libgpsim is not a build requirement: the program does not use it, all
#    microcontroller cores are its own;
#  - translations are compiled before the resources are packed, so parallel
#    make can not lose them;
#  - AppStream metainfo is installed.
#
# This header is plain ASCII and longer than 1 KiB on purpose: rpmbuild from
# ALT rejects a spec whose first bytes are not ASCII. How to update the
# package is described in README-AFALINA.md. The upstream service release and
# the date of the last upstream commit are part of Release.

%define _unpackaged_files_terminate_build 1

%define upstream_sr sr2
%define upstream_date 20260411

# AVR firmware in the examples: not host binaries
%add_verify_elf_skiplist %_datadir/simulide/examples/*
%add_findreq_skiplist %_datadir/simulide/*
%add_findprov_skiplist %_datadir/simulide/*

Name: simulide
Version: 1.1.0
Release: alt2.%upstream_sr.%upstream_date

Summary: Simple real time electronic circuit simulator
Summary(ru_RU.UTF-8): Симулятор электронных схем в реальном времени
License: GPL-3.0-or-later and AGPL-3.0-or-later
Group: Engineering
Url: https://simulide.com
Vcs: https://github.com/Arcachofo/SimuliDE_110

Source: %name-%version.tar

BuildRequires: gcc-c++
BuildRequires: ImageMagick-tools
BuildRequires: qt5-base-devel
BuildRequires: qt5-tools
BuildRequires: qt5-multimedia-devel
BuildRequires: qt5-svg-devel
BuildRequires: qt5-serialport-devel

%description
SimulIDE is a real time electronic circuit simulator intended for hobbyists
and students: analog and digital parts, instruments, PIC, AVR, Arduino, 8051,
Z80 and 6502 microcontrollers and processors. It also has a code editor and a
debugger that call external compilers.

%description -l ru_RU.UTF-8
SimulIDE это симулятор электронных схем в реальном времени для любителей и
студентов: аналоговые и цифровые детали, приборы, микроконтроллеры и
процессоры PIC, AVR, Arduino, 8051, Z80 и 6502. Есть редактор кода с
отладчиком, он вызывает внешние компиляторы.

%prep
%setup

# revision and build date: the upstream commit date instead of "today"
sed -i 's/^    REV_NO = \$\$system(\$(which.*/    REV_NO = %upstream_date/
s/^    BUILD_DATE = \$\$system(\$(which.*/    BUILD_DATE = %upstream_date/
s/lrelease \.\./lrelease-qt5 ../' SimulIDE.pro
grep -q 'REV_NO = %upstream_date' SimulIDE.pro
grep -q 'lrelease-qt5' SimulIDE.pro

sed -i 's/com\.simulide\.simulide\.desktop/%name.desktop/' resources/com.simulide.simulide.metainfo.xml

%build
# translations go into the binary (application.qrc): make them first
for ts in resources/translations/*.ts resources/translations/qt/*.ts; do
	lrelease-qt5 "$ts" -qm "resources/qm/$(basename "$ts" .ts).qm"
done
cd build_XX
%qmake_qt5
%make_build

%install
install -Dpm 0755 build_XX/executables/SimulIDE_*/%name %buildroot%_bindir/%name
mkdir -p %buildroot%_datadir/%name
cp -a resources/data resources/examples %buildroot%_datadir/%name/
find %buildroot%_datadir/%name -type f -exec chmod 0644 {} +
for i in 16 32 48 64 96 128 256; do
	mkdir -p %buildroot%_iconsdir/hicolor/${i}x${i}/apps
	convert resources/icons/%name.png -resize "${i}x${i}" \
		%buildroot%_iconsdir/hicolor/${i}x${i}/apps/%name.png
done
install -Dpm 0644 resources/com.simulide.simulide.metainfo.xml \
	%buildroot%_datadir/metainfo/com.simulide.simulide.metainfo.xml

mkdir -p %buildroot%_desktopdir
cat > %buildroot%_desktopdir/%name.desktop <<END
[Desktop Entry]
Name=SimulIDE
GenericName=Electronic Circuit Simulator
GenericName[ru]=Симулятор электронных схем
Comment=Simulate electronic circuits and microcontrollers
Comment[ru]=Моделирование электронных схем и микроконтроллеров
Exec=%name %%f
Icon=%name
Terminal=false
Type=Application
Categories=Education;Electronics;
END

%files
%doc README.md copyright.txt COPYING
%_bindir/%name
%_datadir/%name
%_desktopdir/%name.desktop
%_datadir/metainfo/com.simulide.simulide.metainfo.xml
%_iconsdir/hicolor/*/apps/%name.png

%changelog
* Fri Dec 25 2026 antioff <nobody@altlinux.org> 1.1.0-alt2.sr2.20260411
- 1.1.0-SR2 with the later fixes of the stable branch, built for p11.
- Drop the unused build dependency on libgpsim.
- Install AppStream metainfo.

* Fri Nov 15 2024 Anton Midyukov <antohami@altlinux.org> 1.1.0-alt1.rev1917
- Release 1.1.0 (Closes: 52052)
