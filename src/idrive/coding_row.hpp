// SPDX-License-Identifier: GPL-3.0-only
// Copyright (C) 2026 Valentin Radu
//
// coding_row.hpp - one row of BMW's coding table in HmiMain3D (L6Coding.cpp, sCODING_FEATURES): one value of a parameter,
// where it sits in the car's coding, and the coded bytes HmiMain3D has read for it. The same 36 bytes in every version
// looked at (3D1007, 3D1307, 3D1309, 3D1407). For aa_entry_plugin.cpp; host test test_coding_row_host.cpp.
#ifndef NBT_CODING_ROW_HPP
#define NBT_CODING_ROW_HPP

struct CodingRow {
    unsigned int zero, param;              // param: the parameter's name (CAMERA_SYSTEM)
    unsigned short block, first, last, offset;
    unsigned char mask, value;
    unsigned short pad;
    unsigned int id, name, data;           // name: the value's name (va_CAMERA_SYSTEM_none); data: the block as coded
    unsigned short len, pad2;
};

// 1 the car is coded so, 0 it is not (as CVACoding::isCodingFeature works it out), -1 not known: no row of the table (the
// search for one goes through the threads' stacks too, where the name's address lies about), or a block the car sent no
// coding for: iDrive puts 1000 zeros there, and 0 is "no camera"
inline int codingRow(const CodingRow& r,const unsigned char* data){
    const unsigned at=(unsigned)r.offset+r.first;
    if(r.block>>4!=0x300||r.pad||r.pad2||!r.mask||!data||at>=r.len||r.len==1000)return -1;
    unsigned m=r.mask,v=data[at];
    while(!(m&1)){m>>=1;v>>=1;}
    return (v&m)==r.value;
}

// iDrive's coding has no parameter for the driver's side, but it has the country: Australia, Japan, Hong Kong, and miles per
// UK gallon (COUNTRY has no value of its own for the UK, it is one of "ece"). Each is codingRow's answer for that value.
// false: not known, no "left": Ireland or South Africa are "ece" with litres
inline bool codedRightHand(int australia,int japan,int hongkong,int mpgUk){
    return australia==1||japan==1||hongkong==1||mpgUk==1;
}

#endif
