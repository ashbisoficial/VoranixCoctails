package com.cocteleria.bar;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Contenido de cada coctelera colocada (por dimensión y posición). */
public class ShakerData extends SavedData {
    private final Map<String, List<String>> map = new HashMap<>();

    public static ShakerData get(ServerLevel level) {
        return level.getServer().overworld().getDataStorage().computeIfAbsent(ShakerData::load, ShakerData::new, "cocteleria_shakers");
    }

    public static String key(ServerLevel level, BlockPos pos) {
        return level.dimension().location() + "|" + pos.asLong();
    }

    public List<String> list(String key) {
        return map.computeIfAbsent(key, k -> new ArrayList<>());
    }

    public void changed() {
        setDirty();
    }

    public void clear(String key) {
        if (map.remove(key) != null) {
            setDirty();
        }
    }

    @Override
    public CompoundTag save(CompoundTag tag) {
        for (Map.Entry<String, List<String>> e : map.entrySet()) {
            if (e.getValue().isEmpty()) continue;
            ListTag l = new ListTag();
            e.getValue().forEach(s -> l.add(StringTag.valueOf(s)));
            tag.put(e.getKey(), l);
        }
        return tag;
    }

    public static ShakerData load(CompoundTag tag) {
        ShakerData d = new ShakerData();
        for (String k : tag.getAllKeys()) {
            List<String> l = new ArrayList<>();
            tag.getList(k, Tag.TAG_STRING).forEach(t -> l.add(t.getAsString()));
            d.map.put(k, l);
        }
        return d;
    }
}
